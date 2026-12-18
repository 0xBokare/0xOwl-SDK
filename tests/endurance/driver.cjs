"use strict";
const assert = require("node:assert/strict"),
  fs = require("node:fs"),
  path = require("node:path");
const { spawn, execFileSync } = require("node:child_process"),
  { createInterface } = require("node:readline");
const { once } = require("node:events");
const ticks = Number(execFileSync("getconf", ["CLK_TCK"]));
const proc = (pid, file) =>
  fs.readFileSync("/proc/" + pid + "/" + file, "utf8");
const sum = (items) => items.reduce((a, b) => a + b, 0);
function monitor(app, guest, win, clients) {
  const prior = new Map();
  return function snapshot() {
    const now = performance.now(),
      all = app.getAppMetrics();
    const result = {
      children: all.length - 1 + clients.length,
      guestListeners: sum(
        guest.eventNames().map((n) => guest.listenerCount(n)),
      ),
      shellListeners: sum(
        win.webContents
          .eventNames()
          .map((n) => win.webContents.listenerCount(n)),
      ),
    };
    for (const [key, wc] of [
      ["guestKiB", guest],
      ["shellKiB", win.webContents],
    ]) {
      const pid = wc.getOSProcessId();
      if (pid && fs.existsSync("/proc/" + pid + "/status"))
        result[key] = Number(/VmRSS:\s+(\d+)/.exec(proc(pid, "status"))[1]);
    }
    for (const [name, ids] of Object.entries({
      main: [process.pid],
      renderers: all.filter((p) => p.type === "Tab").map((p) => p.pid),
      sdk: clients.map((c) => c.pid),
    })) {
      let rss = 0,
        fd = 0,
        cpu = 0;
      for (const pid of ids) {
        try {
          const stat = proc(pid, "stat").split(") ").at(-1).split(" ");
          const used = Number(stat[11]) + Number(stat[12]);
          const prev = prior.get(pid);
          if (prev && now > prev.now)
            cpu += (100000 * (used - prev.used)) / ticks / (now - prev.now);
          prior.set(pid, { used, now });
          rss += Number(/VmRSS:\s+(\d+)/.exec(proc(pid, "status"))[1]);
          // Sandbox restricts renderer fd enumeration. FDSize is capacity only.
          if (name === "renderers")
            fd += Number(/FDSize:\s+(\d+)/.exec(proc(pid, "status"))[1]);
          else fd += fs.readdirSync("/proc/" + pid + "/fd").length;
        } catch (e) {
          if (e.code !== "ENOENT" && e.code !== "ESRCH") throw e;
        }
      }
      result[name + "KiB"] = rss;
      result[name + (name === "renderers" ? "FDSlots" : "FD")] = fd;
      result[name + "CPU"] = Number(cpu.toFixed(2));
    }
    return result;
  };
}
module.exports = async ({
  app,
  guest,
  origin,
  focus,
  act,
  status,
  dialog,
  until,
  win,
}) => {
  const cycles = Number(process.env.CYCLES),
    offset = Number(process.env.SHARD);
  assert([2, 25].includes(cycles) && [0, 1, 2, 3].includes(offset));
  assert.equal(new URL(origin).hostname, "127.0.0.1");
  const cwd = path.resolve("../installed"),
    out = path.resolve("test-diagnostics/endurance.json");
  const clients = [
    [".venv/bin/python", "client.py"],
    ["node", "client.mjs"],
  ].map(([exe, file]) => {
    const child = spawn(exe, [file], {
      cwd,
      stdio: ["pipe", "pipe", "inherit"],
    });
    child.lines = createInterface({ input: child.stdout });
    return child;
  });
  const measure = monitor(app, guest, win, clients);
  const stats = {
    shard: offset,
    cycles,
    connections: 0,
    disconnects: 0,
    navigations: 0,
    forms: 0,
    cancellations: 0,
    discoveries: 0,
    python: 0,
    node: 0,
    failedCycles: 0,
    peak: {},
    samples: [],
    scanMs: [],
  };
  const record = () => fs.writeFileSync(out, JSON.stringify(stats, null, 2));
  let measuring = false;
  async function sample() {
    const { connections, pending, active, draining, queuedBytes } = (
      await status()
    ).resources;
    const row = {
      ...measure(),
      connections,
      pending,
      active,
      draining,
      queuedBytes,
    };
    for (const [key, value] of Object.entries(row))
      stats.peak[key] = Math.max(stats.peak[key] || 0, value);
    return row;
  }
  const timer = setInterval(async () => {
    if (measuring) return;
    measuring = true;
    try {
      await sample();
    } catch {
      stats.sampleErrors = (stats.sampleErrors || 0) + 1;
    } finally {
      measuring = false;
    }
  }, 500);
  try {
    await until(() => !guest.isLoading(), "fixture ready");
    stats.baseline = await sample();
    for (let i = 0; i < cycles * 3; i++) {
      const form = i % 3 === 0,
        index = (i + offset) % 2,
        child = clients[index],
        route = "/cycle-" + i;
      await focus();
      assert.equal(new URL(guest.getURL()).origin, origin);
      const pair = await act({ action: "pair" });
      assert.equal(pair.target.origin, origin);
      const sustained = cycles === 25 && i === 37;
      let response = once(child.lines, "line", {
        signal: AbortSignal.timeout(sustained ? 170000 : 60000),
      });
      response.catch(() => {});
      child.stdin.write(
        JSON.stringify({
          socketPath: pair.socketPath,
          instance: pair.instance,
          code: pair.code,
          origin,
          path: route,
          sustained,
          form,
        }) + "\n",
      );
      const pending = await until(
        async () => (await status()).pending[0],
        "fresh pairing",
      );
      assert.equal(pending.target.origin, origin);
      assert.equal(
        pending.label,
        index ? "Node endurance" : "Python endurance",
      );
      await focus();
      await act({ action: "approve", id: pending.id, allow: true });
      stats.connections++;
      if (sustained) {
        const [summary] = await response;
        const { reads, seconds } = JSON.parse(summary);
        assert.equal(reads, 100);
        assert(seconds >= 99 && seconds < 170);
        stats.sustained = {
          language: index ? "node" : "python",
          reads,
          seconds,
        };
        response = once(child.lines, "line", {
          signal: AbortSignal.timeout(60000),
        });
        response.catch(() => {});
      }
      // Every write traverses the real browser confirmation on this disposable X display.
      for (let j = 0; j < (form ? 11 : 1); j++) await dialog("allow");
      const [line] = await response;
      const result = JSON.parse(line);
      assert.equal(result.forms, form ? 5 : 0);
      assert.equal(result.samples.length, form ? 10 : 0);
      assert.equal(result.cancellations, form ? 1 : 0);
      await until(
        () => guest.getURL() === origin + route && !guest.isLoading(),
        "expected new document",
      );
      await until(async () => {
        const r = (await status()).resources;
        return (
          !r.connections &&
          !r.pending &&
          !r.draining &&
          !r.active &&
          !r.queuedBytes
        );
      }, "complete session drain");
      stats[index ? "node" : "python"]++;
      stats.navigations++;
      stats.disconnects++;
      stats.forms += result.forms;
      stats.cancellations += result.cancellations;
      stats.scanMs.push(...result.samples);
      stats.discoveries += result.samples.length;
      if (i % 3 === 2) {
        stats.samples.push(await sample());
        record();
        console.log(
          "ENDURANCE_CYCLE",
          stats.samples.length,
          stats.forms,
          stats.discoveries,
        );
      }
    }
    stats.final = stats.samples.at(-1);
    stats.scanMs.sort((a, b) => a - b);
    stats.p95 = stats.scanMs[Math.ceil(stats.discoveries * 0.95) - 1];
    stats.p50 = stats.scanMs[Math.ceil(stats.discoveries * 0.5) - 1];
    assert(!stats.sampleErrors);
    assert(stats.final.renderersKiB > 0 && stats.final.sdkKiB > 0);
    // Compare settled listener/descriptor counts to a warm session, not cold startup.
    const warm = stats.samples[0];
    // Pilot run 50218553600. Allow for V8 caches, shared pages and runner scheduling.
    assert(stats.p95 < 100, "Discovery p95 exceeds 100 ms");
    for (const [key, mib] of [
      ["mainKiB", 32],
      ["sdkKiB", 32],
      ["renderersKiB", 128],
    ])
      assert(
        stats.final[key] - warm[key] < mib * 1024,
        key + " exceeds warm RSS allowance",
      );
    for (const key of [
      "guestListeners",
      "shellListeners",
      "sdkFD",
      "mainFD",
      "renderersFDSlots",
      "children",
    ]) {
      const budget = key.includes("FD")
        ? Math.max(8, Math.ceil(warm[key] * 0.25))
        : 2;
      assert(
        stats.final[key] <= warm[key] + budget,
        key + " growth exceeds warmed allowance",
      );
    }
    console.log(
      "ENDURANCE_COMPLETE",
      JSON.stringify({ ...stats, samples: undefined, scanMs: undefined }),
    );
    return stats;
  } catch (error) {
    stats.failedCycles++;
    throw error;
  } finally {
    clearInterval(timer);
    record();
    await Promise.all(
      clients.map(async (child) => {
        if (child.exitCode !== null) return;
        const exit = once(child, "close", {
          signal: AbortSignal.timeout(5000),
        });
        child.stdin.end();
        try {
          const [code] = await exit;
          assert.equal(code, 0);
        } finally {
          if (child.exitCode === null) child.kill();
        }
      }),
    );
  }
};
