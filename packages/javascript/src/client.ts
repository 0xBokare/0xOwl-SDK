import net, { type Socket } from "node:net";
import { lstatSync, realpathSync } from "node:fs";
import { dirname, isAbsolute } from "node:path";
import { randomUUID } from "node:crypto";
import { TextDecoder } from "node:util";
import { CONTRACT, LIMITS, METHODS, PIN, valid } from "./contracts.js";
import { error } from "./errors.js";
import type {
  Capability,
  ConnectResult,
  Method,
  Params,
  ProtocolEvent,
  Result,
} from "./generated.js";

const CONTROL = new Set([
  "protocol.info",
  "session.info",
  "session.capabilities",
  "session.disconnect",
  "request.cancel",
  "workflow.status",
  "workflow.pause",
  "workflow.resume",
  "events.subscribe",
  "events.unsubscribe",
]);
const PRE_DISPATCH = new Set([
  "INVALID_REQUEST",
  "UNSUPPORTED_METHOD",
  "AUTHENTICATION_REQUIRED",
  "AUTHENTICATION_FAILED",
  "CAPABILITY_DENIED",
  "PRIVATE_TAB_DENIED",
  "OPERATION_BUSY",
  "RATE_LIMITED",
]);
const EVENT_LIMIT = 100;
export interface ConnectOptions {
  socketPath: string;
  instance: string;
  capabilities?: readonly Capability[];
  label?: string;
  credentialProvider?: () => string | Promise<string>;
}
export interface RequestOptions {
  signal?: AbortSignal;
}
interface Pending {
  method: string;
  resolve: (value: any) => void;
  reject: (reason: unknown) => void;
  timer: NodeJS.Timeout;
  deadline: number;
  uncertain: boolean;
}
function identity(path: string): string {
  try {
    if (
      process.platform !== "linux" ||
      !isAbsolute(path) ||
      Buffer.byteLength(path) > 107 ||
      realpathSync(path) !== path
    )
      throw Error();
    const d = lstatSync(dirname(path)),
      s = lstatSync(path),
      uid = process.getuid?.();
    if (
      !d.isDirectory() ||
      !s.isSocket() ||
      d.uid !== uid ||
      s.uid !== uid ||
      (d.mode & 0o777) !== 0o700 ||
      (s.mode & 0o777) !== 0o600
    )
      throw Error();
    return [d.dev, d.ino, s.dev, s.ino].join(":");
  } catch {
    throw error("ENDPOINT_INVALID");
  }
}
export async function hiddenPair(): Promise<string> {
  if (!process.stdin.isTTY || !process.stdin.setRawMode)
    throw error("AUTHENTICATION_FAILED");
  return new Promise((resolve, reject) => {
    let value = "",
      finished = false;
    const raw = process.stdin.isRaw;
    process.stderr.write("One-use pairing code (hidden): ");
    const finish = (ok: boolean) => {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      process.stdin.off("data", input);
      process.stdin.setRawMode(raw);
      process.stdin.pause();
      process.stderr.write("\n");
      if (ok) resolve(value);
      else reject(error("AUTHENTICATION_FAILED"));
    };
    const input = (chunk: Buffer) => {
      for (const c of chunk.toString()) {
        if (c === "\r" || c === "\n") return finish(true);
        if (c === "\x03" || c === "\x04") return finish(false);
        if (c === "\x7f" || c === "\b") value = value.slice(0, -1);
        else if (/^[a-f0-9]$/.test(c) && value.length < 64) value += c;
        else return finish(false);
      }
    };
    const timer = setTimeout(() => finish(false), 60000);
    process.stdin.setRawMode(true);
    process.stdin.on("data", input);
    process.stdin.resume();
  });
}
export class Operation<M extends Method> {
  constructor(
    readonly id: string,
    readonly result: Promise<Result<M>>,
    private readonly client: Client,
  ) {}
  cancel(): Promise<Result<"request.cancel">> {
    return this.client.request("request.cancel", { id: this.id });
  }
}
export class Client {
  #socket: Socket;
  #token: string | null = null;
  #session: string | null = null;
  #expires = 0;
  #target: ConnectResult["target"] | null = null;
  #caps: Capability[] = [];
  #pending = new Map<string, Pending>();
  #events: ProtocolEvent[] = [];
  #waiters = new Set<() => void>();
  #sequence = 0;
  #buffer = Buffer.alloc(0);
  #closed = false;
  #reason = "CONNECTION_CLOSED";
  #requests = 0;
  private constructor(
    socket: Socket,
    readonly instance: string,
  ) {
    this.#socket = socket;
    socket.on("data", (b) => this.receive(b));
    socket.on("error", () => this.terminate("CONNECTION_CLOSED"));
    socket.on("end", () =>
      this.terminate(
        this.#buffer.length ? "INVALID_RESPONSE" : "CONNECTION_CLOSED",
      ),
    );
    socket.on("close", () => this.terminate("CONNECTION_CLOSED"));
  }
  static async connect(options: ConnectOptions): Promise<Client> {
    const before = identity(options.socketPath),
      caps = [...(options.capabilities ?? ["metadata"])];
    if (
      !caps.length ||
      new Set(caps).size !== caps.length ||
      caps.some((c) => !CONTRACT.capabilities.includes(c))
    )
      throw error("INVALID_REQUEST");
    const socket = net.createConnection({ path: options.socketPath }),
      client = new Client(socket, options.instance);
    try {
      await new Promise<void>((resolve, reject) => {
        const timer = setTimeout(() => {
          cleanup();
          reject(error("CLIENT_TIMEOUT"));
        }, 5000);
        const connected = () => {
            cleanup();
            resolve();
          },
          failed = () => {
            cleanup();
            reject(error("CONNECTION_CLOSED"));
          };
        const cleanup = () => {
          clearTimeout(timer);
          socket.off("connect", connected);
          socket.off("error", failed);
          socket.off("close", failed);
        };
        socket.once("connect", connected);
        socket.once("error", failed);
        socket.once("close", failed);
      });
      if (identity(options.socketPath) !== before)
        throw error("ENDPOINT_INVALID");
      let pair: string;
      try {
        pair = await (options.credentialProvider ?? hiddenPair)();
      } catch {
        throw error("AUTHENTICATION_FAILED");
      }
      const handshake = client.exchange(
        "session.connect",
        {
          instance: options.instance,
          pair,
          label: options.label ?? "Node SDK",
          capabilities: caps,
        },
        65000,
      );
      pair = "";
      const result = (await handshake.result) as ConnectResult;
      let origin: URL;
      try {
        origin = new URL(result.target.origin);
      } catch {
        throw error("INVALID_RESPONSE");
      }
      if (
        !["http:", "https:"].includes(origin.protocol) ||
        origin.origin !== result.target.origin ||
        origin.username ||
        origin.password
      )
        throw error("INVALID_RESPONSE");
      if (
        client.closed ||
        result.instance !== options.instance ||
        result.session !== result.id ||
        result.expires <= Date.now() ||
        result.capabilities.length !== caps.length ||
        !caps.every((c) => result.capabilities.includes(c)) ||
        result.expires > Date.now() + LIMITS.sessionMs + 1000 ||
        result.label !== (options.label ?? "Node SDK") ||
        result.operation !== null ||
        result.quota.requestsRemaining > LIMITS.requests ||
        result.quota.mutationsRemaining > LIMITS.mutations
      )
        throw error("INVALID_RESPONSE");
      client.#token = result.token;
      client.#session = result.session;
      client.#expires = result.expires;
      client.#target = result.target;
      client.#caps = caps;
      const info = await client.request("protocol.info", {});
      if (
        info.version !== 1 ||
        info.instance !== options.instance ||
        Object.keys(info.limits).length !== Object.keys(LIMITS).length ||
        Object.entries(LIMITS).some(
          ([k, v]) => (info.limits as Record<string, number>)[k] !== v,
        )
      )
        throw error("INCOMPATIBLE_BROWSER");
      if (
        caps.includes("metadata") &&
        (await client.request("browser.version", {})).version !==
          PIN.browserVersion
      )
        throw error("INCOMPATIBLE_BROWSER");
      return client;
    } catch (e) {
      await client.close();
      throw e;
    }
  }
  get closed() {
    return this.#closed;
  }
  private wake() {
    for (const wake of [...this.#waiters]) wake();
  }
  private terminate(code: string) {
    if (this.#closed) return;
    this.#closed = true;
    this.#reason = code;
    this.#token = null;
    this.#buffer = Buffer.alloc(0);
    for (const [id, p] of this.#pending) {
      clearTimeout(p.timer);
      p.reject(error(code, id, p.uncertain));
    }
    this.#pending.clear();
    this.#socket.destroy();
    this.wake();
  }
  private receive(chunk: Buffer) {
    if (this.closed) return;
    try {
      let offset = 0;
      while (offset < chunk.length && !this.closed) {
        const nl = chunk.indexOf(10, offset),
          end = nl < 0 ? chunk.length : nl,
          part = chunk.subarray(offset, end);
        if (this.#buffer.length + part.length + 1 > LIMITS.response)
          throw Error();
        this.#buffer = Buffer.concat([this.#buffer, part]);
        if (nl < 0) break;
        const value = JSON.parse(
          new TextDecoder("utf-8", { fatal: true }).decode(this.#buffer),
        );
        this.#buffer = Buffer.alloc(0);
        offset = nl + 1;
        if (!value || typeof value !== "object" || Array.isArray(value))
          throw Error();
        if (Object.hasOwn(value, "event")) {
          if (!valid("event", value) || value.sequence <= this.#sequence)
            throw Error();
          this.#sequence = value.sequence;
          if (this.#events.length >= EVENT_LIMIT) {
            this.terminate("EVENT_OVERFLOW");
            return;
          }
          this.#events.push(value);
          this.wake();
          if (value.event === "session.ended")
            this.terminate(value.data.reason);
          continue;
        }
        const p = this.#pending.get(value.id);
        if (!p) throw Error();
        if (performance.now() >= p.deadline) {
          this.terminate("CLIENT_TIMEOUT");
          return;
        }
        if (Object.hasOwn(value, "error")) {
          if (!valid("failure", value)) throw Error();
          this.#pending.delete(value.id);
          clearTimeout(p.timer);
          p.reject(
            error(
              value.error.code,
              value.id,
              p.uncertain && !PRE_DISPATCH.has(value.error.code),
            ),
          );
        } else {
          if (
            !valid("response", value) ||
            !valid(
              p.method === "session.connect"
                ? "connectResult"
                : p.method + ":result",
              value.result,
            )
          )
            throw Error();
          if (p.method !== "session.connect")
            this.validateScope(p.method, value.result);
          this.#pending.delete(value.id);
          clearTimeout(p.timer);
          p.resolve(value.result);
        }
      }
    } catch {
      this.terminate("INVALID_RESPONSE");
    }
  }
  private validateScope(method: string, v: any) {
    const sameTarget = (x: any) =>
      this.#target !== null &&
      Object.entries(this.#target).every(([k, value]) => x[k] === value);
    const sameCaps = (x: Capability[]) =>
      x.length === this.#caps.length && this.#caps.every((c) => x.includes(c));
    if (
      method === "session.info" &&
      (v.id !== this.#session ||
        !sameTarget(v.target) ||
        v.expires !== this.#expires ||
        !sameCaps(v.capabilities) ||
        v.quota.requestsRemaining > LIMITS.requests ||
        v.quota.mutationsRemaining > LIMITS.mutations)
    )
      throw Error();
    if (method === "session.capabilities" && !sameCaps(v)) throw Error();
    if (
      ["tab.info", "page.info", "tab.listAuthorized"].includes(method) &&
      !(method === "tab.listAuthorized" ? v : [v]).every(sameTarget)
    )
      throw Error();
    if (method === "page.url" && v.url !== this.#target?.origin) throw Error();
  }
  private exchange(method: string, params: unknown, timeout: number) {
    if (this.closed) throw error(this.#reason);
    if (
      this.#pending.size >= 4 ||
      (!CONTROL.has(method) &&
        [...this.#pending.values()].some((p) => !CONTROL.has(p.method)))
    )
      throw error("CLIENT_BUSY");
    if (this.#requests >= LIMITS.requests) throw error("RATE_LIMITED");
    const id = randomUUID();
    const base = { version: 1, id, method, params };
    let msg: unknown;
    if (method === "session.connect") {
      if (this.#requests || !valid("connect", base))
        throw error("INVALID_REQUEST");
      msg = base;
    } else {
      if (!this.#token || !this.#session)
        throw error("AUTHENTICATION_REQUIRED");
      if (this.#expires <= Date.now()) {
        this.terminate("SESSION_EXPIRED");
        throw error("SESSION_EXPIRED");
      }
      if (!Object.hasOwn(METHODS, method)) throw error("UNSUPPORTED_METHOD");
      msg = {
        ...base,
        instance: this.instance,
        session: this.#session,
        token: this.#token,
      };
      if (!valid("request", msg) || !valid(method + ":params", params))
        throw error("INVALID_REQUEST");
    }
    let data: Buffer;
    try {
      const encoded = JSON.stringify(msg);
      const wire = JSON.parse(encoded);
      if (
        !valid(method === "session.connect" ? "connect" : "request", wire) ||
        (method !== "session.connect" &&
          !valid(method + ":params", wire.params))
      )
        throw Error();
      data = Buffer.from(encoded + "\n", "utf8");
    } catch {
      throw error("INVALID_REQUEST");
    }
    if (data.length - 1 > LIMITS.frame) throw error("PAYLOAD_TOO_LARGE");
    if (this.#socket.writableLength + data.length > LIMITS.frame * 2) {
      this.terminate("RATE_LIMITED");
      throw error("RATE_LIMITED");
    }
    const result = new Promise<any>((resolve, reject) => {
      const timer = setTimeout(() => this.terminate("CLIENT_TIMEOUT"), timeout);
      this.#pending.set(id, {
        method,
        resolve,
        reject,
        timer,
        deadline: performance.now() + timeout,
        uncertain:
          Object.hasOwn(METHODS, method) && METHODS[method].kind !== "read",
      });
      this.#requests++;
      try {
        this.#socket.write(data);
      } catch {
        this.terminate("CONNECTION_CLOSED");
      }
    });
    // A handle may be consumed later, e.g. while the caller requests cancellation.
    void result.catch(() => {});
    return { id, result };
  }
  start<M extends Method>(
    method: M,
    params: Params<M>,
    options: RequestOptions = {},
  ): Operation<M> {
    if (options.signal?.aborted) throw error("OPERATION_CANCELLED");
    if (!Object.hasOwn(METHODS, method)) throw error("UNSUPPORTED_METHOD");
    const { id, result } = this.exchange(
      method,
      params,
      method === "workflow.run" ? 125000 : 40000,
    );
    const operation = new Operation<M>(id, result, this);
    if (options.signal) {
      const signal = options.signal,
        abort = () => {
          void operation.cancel().catch(() => {});
        };
      signal.addEventListener("abort", abort, { once: true });
      if (signal.aborted) abort();
      void result.then(
        () => signal.removeEventListener("abort", abort),
        () => signal.removeEventListener("abort", abort),
      );
    }
    return operation;
  }
  async request<M extends Method>(
    method: M,
    params: Params<M>,
    options?: RequestOptions,
  ): Promise<Result<M>> {
    return this.start(method, params, options).result;
  }
  async nextEvent(timeoutMs = 5000): Promise<ProtocolEvent | null> {
    if (!Number.isInteger(timeoutMs) || timeoutMs < 0 || timeoutMs > 60000)
      throw error("INVALID_REQUEST");
    if (this.#events.length) return this.#events.shift()!;
    if (this.closed || !timeoutMs) return null;
    if (this.#waiters.size >= 1) throw error("CLIENT_BUSY");
    await new Promise<void>((resolve) => {
      const wake = () => {
        clearTimeout(timer);
        this.#waiters.delete(wake);
        resolve();
      };
      const timer = setTimeout(wake, timeoutMs);
      this.#waiters.add(wake);
    });
    return this.#events.shift() ?? null;
  }
  async close(): Promise<void> {
    if (!this.closed && this.#session) {
      try {
        await this.exchange("session.disconnect", {}, 2000).result;
      } catch {}
    }
    this.terminate("CONNECTION_CLOSED");
  }
}
