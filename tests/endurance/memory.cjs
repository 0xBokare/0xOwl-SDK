"use strict";
// Private Electron test harness. No renderer IPC additions or remote debugger.
const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const { spawn, execFileSync } = require("node:child_process"),
  { once } = require("node:events");
const { BrowserWindow, webContents } = require("electron");
const delay = (ms) => new Promise((r) => setTimeout(r, ms));
const inventory = require("./descriptors.cjs");
const sdk = require("./endurance.cjs");
module.exports = async (ctx) => {
  const {
    app,
    win,
    guest,
    origin,
    until,
    focus,
    act,
    status,
    command,
    layout,
    call,
    ui,
    connect,
    tmp,
  } = ctx;
  const minutes = Number(process.env.MINUTES);
  assert([0, 30, 60, 120].includes(minutes));
  const wc = win.webContents,
    debug = wc.debugger;
  assert(!debug.isAttached());
  debug.attach("1.3");
  const start = performance.now(),
    elapsed = () => Math.round(performance.now() - start);
  const root = path.join(tmp, "project");
  const file = path.resolve("test-diagnostics/memory.json");
  const counts = {},
    data = {
      minutes,
      revision: process.env.GITHUB_SHA,
      counts,
      windows: [],
      samples: [],
      outcome: "incomplete",
    };
  const add = (key, n = 1) => (counts[key] = (counts[key] || 0) + n);
  const save = () => {
    fs.writeFileSync(file + ".part", JSON.stringify(data));
    fs.renameSync(file + ".part", file);
  };
  const processes = () => app.getAppMetrics();
  const rss = (pid) =>
    Number(
      /VmRSS:\s+(\d+)/.exec(
        fs.readFileSync("/proc/" + pid + "/status", "utf8"),
      )[1],
    );
  const num = (type) =>
    process.getActiveResourcesInfo().filter((r) => r === type).length;
  const listeners = (c) =>
    c.eventNames().reduce((sum, n) => sum + c.listenerCount(n), 0);
  const terminal = (action, args = {}) =>
    call("localTerminal", { action, ...args });
  const project = (action, args = {}) => call("project", { action, ...args });
  const settings = async () => {
    await focus();
    await layout({ action: "mode", kind: "workspace", mode: "docked" });
    await layout({ action: "tool", tool: "settings" });
    await until(
      () => ui('!!document.querySelector("select[aria-label=Theme]")'),
      "settings",
    );
  };
  const mode = async (value) => {
    await focus();
    await layout({ action: "mode", kind: "terminal", mode: value });
  };
  const initial = (await call("getState")).active;
  // Delta per role, independent of other calls to Electron getAppMetrics.
  const ticks = Number(execFileSync("getconf", ["CLK_TCK"]));
  const previous = new Map();
  function intervalCPU(role, pid) {
    const now = performance.now();
    const stat = fs.readFileSync("/proc/" + pid + "/stat", "utf8").split(") ").at(-1).split(" ");
    const used = Number(stat[11]) + Number(stat[12]);
    const last = previous.get(role);
    previous.set(role, { pid, used, now });
    if (!last || pid !== last.pid || now - last.now < 250) return null;
    return Number((100000 * (used - last.used) / ticks / (now - last.now)).toFixed(2));
  }
  const samples = async (phase) => {
    const all = processes(),
      s = await status();
    const dom = await debug.sendCommand("Memory.getDOMCounters");
    const heap = await debug.sendCommand("Runtime.getHeapUsage");
    const guestHeap = await guest.executeJavaScript(
      "performance.memory.usedJSHeapSize",
    );
    const row = {
      phase,
      intervalCPU: {
        main: intervalCPU("main", process.pid),
        shell: intervalCPU("shell", wc.getOSProcessId()),
        guest: intervalCPU("guest", guest.getOSProcessId()),
      },
      ms: elapsed(),
      mainKiB: Math.round(process.memoryUsage().rss / 1024),
      mainHeap: process.memoryUsage().heapUsed,
      shellKiB: rss(wc.getOSProcessId()),
      guestKiB: rss(guest.getOSProcessId()),
      gpuKiB:
        all
          .filter((p) => p.type === "GPU")
          .reduce((a, p) => a + rss(p.pid), 0) || null,
      shellHeap: heap.usedSize,
      shellHeapCapacity: heap.totalSize,
      guestHeap,
      ...dom,
      liveElements: await ui('document.getElementsByTagName("*").length'),
      descriptorClasses: inventory(),
      mainFD: fs.readdirSync("/proc/self/fd").length,
      processes: all.length,
      contents: webContents.getAllWebContents().length,
      watchers: num("FSEventWrap"),
      timers: num("Timeout"),
      childHandles: num("ProcessWrap"),
      shellListeners: listeners(wc),
      guestListeners: listeners(guest),
      sessions: s.clients.length,
      activity: s.activity.length,
      ...s.resources,
      terminals: (await terminal("state")).sessions.length,
      cpu: all.reduce((r, p) => {
        r[p.type] = (r[p.type] || 0) + p.cpu.percentCPUUsage;
        return r;
      }, {}),
    };
    data.samples.push(row);
    return row;
  };
  async function browse() {
    await roundTrip();
    await themes();
  }
  async function roundTrip(variant = "painted") {
    await focus();
    const next = await command("tab new");
    if (variant === "blank") {
      await command("tab switch " + initial);
      await command("tab close " + next);
      return;
    }
    await command("open " + origin + "/transient");
    const tab = await until(
      () =>
        webContents
          .getAllWebContents()
          .find((c) => c.getURL() === origin + "/transient" && !c.isLoading()),
      "new tab",
    );
    if (!variant.startsWith("single")) {
      await tab.loadURL(origin + "/second");
      async function navigate(trigger, url) {
        const done = once(tab, "did-finish-load", {
          signal: AbortSignal.timeout(15000),
        });
        trigger();
        await done;
        assert.equal(tab.getURL(), origin + url);
      }
      await navigate(() => tab.reload(), "/second");
      add("reloads");
      await navigate(() => tab.navigationHistory.goBack(), "/transient");
      add("back");
      await navigate(() => tab.navigationHistory.goForward(), "/second");
      add("forward");
    }
    // did-finish-load can precede the first compositor surface. Poll only
    // the local fixture. No pixels are written or sent to the renderer.
    if (variant.endsWith("painted")) {
      await until(async () => !(await tab.capturePage()).isEmpty(), "fixture paint");
    }
    const pid = tab.getOSProcessId();
    await focus();
    await command("tab switch " + initial);
    if (variant === "single-switch") {
      await until(async () => !(await guest.capturePage()).isEmpty(), "original tab visible");
    }
    await command("tab close " + next);
    await until(() => tab.isDestroyed(), "tab released");
    if (variant === "single-exit") {
      await until(() => !processes().some(p => p.pid === pid), "renderer exit");
    }
    add("tabRoundTrips");
  }
  async function themes() {
    await layout({ action: "mode", kind: "workspace", mode: "hidden" });
    await until(
      () => ui('!document.querySelector(".settings-workspace")'),
      "hidden",
    );
    await settings();
    for (const theme of ["light", "dark"]) {
      await ui(
        '(()=>{const s=document.querySelector("select[aria-label=Theme]");s.value=' +
          JSON.stringify(theme) +
          ';s.dispatchEvent(new Event("change",{bubbles:true}))})()',
      );
      await until(
        () =>
          ui(
            'document.querySelector("select[aria-label=Theme]").value===' +
              JSON.stringify(theme),
          ),
        "selection",
      );
      await ui(
        'document.querySelector("select[aria-label=Theme]").form.requestSubmit()',
      );
      await until(
        async () =>
          (await call("getSettings")).theme === theme &&
          (await ui(
            "document.documentElement.dataset.theme===" + JSON.stringify(theme),
          )),
        "theme",
      );
      add("themeChanges");
    }
  }
  async function permission() {
    const c = await connect(["metadata", "events"]);
    try {
      await c.request("events.subscribe");
      await assert.rejects(c.request("page.scan"), {
        code: "CAPABILITY_DENIED",
      });
      assert.equal(
        (await c.request("page.title")).title,
        "Bowl protocol fixture",
      );
      add("denialRecoveries");
      await focus();
      await act({ action: "revoke", id: c.session });
      await until(() => c.closed, "revocation");
      await assert.rejects(c.request("page.title"));
      assert.equal(c.pending.size, 0);
      add("revocations");
    } finally {
      await c.disconnect();
    }
  }
  async function editor() {
    await focus();
    await layout({ action: "tool", tool: "project" });
    await until(
      () => ui('!!document.querySelector(".project-workspace")'),
      "project",
    );
    const { root: r } = await project("recent", { index: 0 });
    assert(r.path === root && !r.trusted);
    await until(
      () =>
        ui('!!document.querySelector(".project-tree button[title=sample]")'),
      "tree",
    );
    await ui(
      'document.querySelector(".project-tree button[title=sample]").dispatchEvent(new MouseEvent("dblclick",{bubbles:true}))',
    );
    await until(
      () => ui('!!document.querySelector(".cm-content")'),
      "opened editor",
    );
    const approval = spawn(
      "node",
      [
        path.join(__dirname, "native-browser-dialog.cjs"),
        "Trust local project",
        "allow",
      ],
      { stdio: "inherit" },
    );
    const done = once(approval, "close");
    await focus();
    const trusted = await project("trust", { id: r.id, value: true });
    assert.equal((await done)[0], 0);
    assert(trusted.root.trusted);
    add("projects");
    return r.id;
  }
  async function terminals(i) {
    await focus();
    await terminal("view", { view: "system" });
    const pids = [];
    async function run(profile, text, marker) {
      await focus();
      const { id } = await terminal("create", { profile });
      const pid = await until(
        async () =>
          (await terminal("state")).sessions.find((s) => s.id === id)?.pid,
        "started " + profile,
      );
      pids.push(pid);
      const output = async () =>
        (await terminal("read", { id, after: 0 })).entries
          .map((x) => x.text)
          .join("");
      await until(async () => (await output()).length > 0, "prompt " + profile);
      await focus();
      await terminal("input", { id, text: text + "\n" });
      await until(
        async () => (await output()).includes(marker),
        "output " + profile,
      );
      add(profile);
      return id;
    }
    const bash = await run(
      "bash",
      "seq 1 6000; printf 'OUTPUT_%s\\n' FINISHED",
      "OUTPUT_FINISHED",
    );
    add("outputLines", 6000);
    const py = await run("python", 'print("PY_"+"OK")', "PY_OK");
    await focus();
    await terminal("split", {
      id: py,
      direction: i % 2 ? "horizontal" : "vertical",
    });
    assert.equal((await terminal("state")).groups.length, 2);
    add("splits");
    const node = await run("node", 'console.log("NODE_"+"OK")', "NODE_OK");
    await samples("loaded");
    if (i % 3 === 0) {
      for (const placement of ["overlay", "floating"]) {
        await mode(placement);
        const target = await until(
          () =>
            webContents
              .getAllWebContents()
              .find((c) => c.getURL().includes("toolWindow=terminal")),
          "separate terminal",
        );
        await until(
          () =>
            target.executeJavaScript(
              '!!document.querySelector(".native-terminal-host")',
            ),
          "moved terminal",
        );
        assert.equal(
          (
            await target.executeJavaScript(
              'window.zero.localTerminal({action:"state"})',
            )
          ).sessions.length,
          3,
        );
        await mode("docked");
        await until(() => target.isDestroyed(), "terminal surface disposed");
        await until(
          () => ui('!!document.querySelector(".native-terminal-host")'),
          "reattach",
        );
        add(placement);
      }
    }
    return async () => {
      await focus();
      await terminal("stop", { id: node });
      assert.equal(
        (await terminal("state")).sessions.find((s) => s.id === node).status,
        "exited",
      );
      add("processStops");
      for (const id of [node, py, bash]) {
        await focus();
        await terminal("close", { id });
        add("terminalClosures");
      }
      await until(
        () => pids.every((pid) => !fs.existsSync("/proc/" + pid)),
        "PTY children released",
      );
    };
  }
  async function exercise(kind) {
    const row = await sdk(ctx);
    for (const k of [
      "connections",
      "disconnects",
      "forms",
      "navigations",
      "discoveries",
      "cancellations",
      "python",
      "node",
    ])
      add("sdk_" + k, row[k]);
    data.sdk.push({
      kind,
      ms: elapsed(),
      baseline: row.baseline,
      peak: row.peak,
      final: row.final,
      p95: row.p95,
    });
  }
  async function inspectDocument() {
    for(let index=0;index<2;index++){
      await layout({action:"tool",tool:"browser"});
      await until(()=>ui('!!document.querySelector("#explore-dom")'),"open Inspector");
      await ui('document.querySelector("#explore-dom").click()');
      await until(()=>ui('document.querySelector(\'[aria-label="Explore document"]\')?.textContent.includes("html")'),"lazy document root");
      await settings();
      await until(()=>ui('!document.querySelector("#explore-dom")'),"Inspector closed");
      await until(async()=>{const state=await call("getState");return state.active===initial&&state.tabs.some(t=>t.id===initial&&!t.busy);},"Inspector cleanup drained");
      add("inspectorCycles");
    }
    data.inspections ??= [];
    const timing = { bytes: 0, queries: [], selections: [], highlights: [] };
    const timed = async (line,group) => {
      const before = performance.now();
      const result = await command(line);
      timing[group].push(performance.now()-before);
      timing.bytes += Buffer.byteLength(JSON.stringify(result));
      return result;
    };
    for(let n=0;n<20;n++){
      const found=await timed('dom find body','queries');
      assert.equal(found.rows.length,1);
      add('domQueries');
      if(n%2===0){
        const id=found.rows[0].ref;
        assert.equal((await timed('dom inspect '+id,'selections')).rows[0].tag,'body');
        add('domSelections');
        await timed('dom highlight '+id,'highlights');
        add('domHighlights');
      }
    }
    await command('dom highlight clear');
    data.inspections.push(timing);
  }
  async function programs() {
    const library = (action, extra) => call("workflowLibrary", { action, ...extra });
    const workflow = {
      name: "Measured checkpoint", version: 2, origin,
      limits: { steps: 20, iterations: 12, ms: 15000 },
      steps: [
        { action: "repeat", breakpoint: true, count: 10, steps: [
          { action: "locate", target: { role: "textbox", name: "Search fixture" }, as: "count" }
        ] },
        { action: "assert", when: { left: { from: "count" }, op: "eq", right: { literal: 1 } } },
      ]
    };
    const wait = { ...workflow, steps: [
      { action: "wait", when: { is: "text", value: "absent-program-marker" }, timeoutMs: 10000 }
    ] };
    await focus();
    data.programs ??= [];
    const times = {};
    const bad = await library("validate", { workflow: { ...workflow, steps: [{ action: "repeat", count: 999 }] } });
    assert.equal(bad.ok, false);
    add("invalidPrograms");
    for (const item of [workflow, wait]) {
      const { id } = await library("save", { id: null, workflow: item });
      const before = performance.now();
      const plan = await command("workflow prepare " + id);
      const pending = call("command", plan.command);
      await until(async () => (await command("workflow status")).status === (item === wait ? "waiting" : "paused"), "workflow checkpoint");
      if (item === wait) {
        const t = performance.now();
        await command("workflow stop");
        assert.equal((await pending).code, "CANCELLED");
        times.cancelMs = performance.now() - t;
        add("programCancellations");
      } else {
        times.startMs = performance.now() - before;
        const t = performance.now();
        await command("workflow resume");
        const result = await pending;
        assert.equal(result.ok, true, result.code);
        assert.equal(result.data.operations, 10);
        times.resumedMs = performance.now() - t;
        add("programResumes");
        add("programLocators", 10);
      }
      await library("delete", { id });
    }
    const start = performance.now();
    assert.equal(await command('locator count \'{"role":"textbox","name":"Search fixture"}\''), 1);
    times.locatorMs = performance.now() - start;
    add("programLocators");
    data.programs.push(times);
  }
  async function studio() {
    data.studio ??= [];
    for (let i=0; i<2; i++) {
      const t=performance.now();
      await layout({action:"tool",tool:"workflows"});
      await until(()=>ui('!!document.querySelector(".studio-board")'),"Studio mounted");
      const timing={openMs:performance.now()-t};
      const sample=await ui(`(async()=>{
        const frame=()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())));
        const workflow=()=>JSON.parse(document.querySelector('.workflow-editor').value);
        const click=label=>Array.from(document.querySelectorAll('.workflow-workspace button')).find(b=>b.textContent.trim()===label&&!b.disabled).click();
        const start=performance.now();
        const before=workflow().steps.length;
        for(let j=0;j<5;j++){
          document.querySelector('[data-add=log]').click();
          await frame();
        }
        await frame();
        const editMs=performance.now()-start;
        if(workflow().steps.length!==before+5)throw Error('Lost visual edit');
        click('Undo');await frame();
        if(workflow().steps.length!==before+4)throw Error('Undo mismatch');
        click('Redo');await frame();
        if(workflow().steps.length!==before+5)throw Error('Redo mismatch');
        const result=workflow();
        const zoom=performance.now();click('+');await frame();click('−');await frame();
        const zoomMs=performance.now()-zoom;
        for(let j=0;j<5;j++){click('Undo');await frame()}
        if(workflow().steps.length!==before)throw Error('Undo cleanup');
        return {result,editMs,zoomMs}
      })()`);
      const start=performance.now();
      const check=await call("workflowLibrary",{action:"validate",workflow:sample.result});
      assert.equal(check.ok,true);
      timing.validationMs=performance.now()-start;
      timing.editFiveMs=sample.editMs;
      timing.zoomPairMs=sample.zoomMs;
      await settings();
      await until(()=>ui('!document.querySelector(".studio-board")'),"Studio closed");
      data.studio.push(timing);add("studioCycles");add("studioEdits",5);add("studioUndoRedo");add("studioValidations");
    }
  }
  async function extensionCycle() {
    data.stage = "extensions";
    data.extensionTimings ??= [];
    const start = performance.now();
    await layout({action:"tool",tool:"extensions"});
    await until(()=>ui('document.querySelectorAll(".extension-workspace .library-row").length===9'),"extension catalog");
    const catalogMs = performance.now()-start;
    const open = performance.now();
    await ui(`document.querySelector('[aria-label="Developer mode"]').click()`);
    await until(()=>ui('!!document.querySelector(".extension-author")'),"author");
    const studioMs = performance.now()-open;
    const check = performance.now();
    await ui('document.querySelector(".extension-author .primary").click()');
    await until(()=>ui('document.querySelector(".extension-author output").textContent.includes("Valid for this version")'),"validate extension");
    const validationMs = performance.now()-check;
    await settings();
    await until(()=>ui('!document.querySelector(".extension-workspace")'),"extension closed");
    const id = "zero.page-information";
    const a = performance.now();
    const pending = await command("extension install "+id);
    await command(pending.command);
    await command("extension enable "+id);
    const installMs = performance.now()-a;
    const executionMs = [];
    for(let run=0;run<5;run++){
      const plan=await command("extension prepare "+id);
      const b=performance.now();
      const result=await command(plan.command);
      assert.equal(result.status.status,"completed");
      executionMs.push(performance.now()-b);
      add("extensionExecutions");
    }
    await command("extension disable "+id);
    await command("extension remove "+id);
    data.extensionTimings.push({catalogMs,studioMs,validationMs,installMs,executionMs});
    add("extensionCycles");
  }
  async function diagnosticsCycle() {
    data.stage = "diagnostics";
    data.diagnosticTimings ??= [];
    assert.equal(new URL(guest.getURL()).origin, origin);
    const start = performance.now();
    await layout({action:"tool",tool:"network"});
    await until(()=>ui('!!document.querySelector(".network-workspace")'),"network");
    const networkMs = performance.now()-start;
    await command("network clear");
    await command("network start");
    try {
      await guest.executeJavaScript(`Promise.all(Array.from({length:5},(_,i)=>fetch('/diagnostics?i='+i,{cache:'no-store'}).then(r=>r.text()))).then(()=>true)`);
      await until(async()=> (await command("network list")).filter(r=>r.type==="Fetch" && r.state==="finished").length>=5,"five local requests");
      add("diagnosticRequests",5);
    } finally { await command("network stop"); }
    assert.equal((await command("network status")).mode,"stopped");
    const security = performance.now();
    await layout({action:"tool",tool:"security"});
    await until(()=>ui('!!document.querySelector(".security-workspace .security-json")'),"security evidence");
    const securityMs = performance.now()-security;
    const open = performance.now();
    await layout({action:"tool",tool:"diagnostics"});
    await until(()=>ui('!!document.querySelector(".diagnostics")'),"diagnostics");
    await ui('Array.from(document.querySelectorAll(".diagnostics button")).find(b=>b.textContent.trim()==="Performance").click()');
    await until(()=>ui('!!document.querySelector(".diagnostics [data-diagnostic=Performance]")'),"performance");
    const performanceMs = performance.now()-open;
    const listeners = guest.listenerCount("console-message");
    await command("console clear");
    await command("diagnostics start");
    await command("performance start 2");
    try {
      const eventStart = performance.now();
      await guest.executeJavaScript("for(let i=0;i<10;i++){console.warn('SYNTHETIC_DIAGNOSTIC_PRIVATE')}true");
      const seen=await until(async()=>{
        const batch=await command("console warnings");
        return batch.events.filter(e=>e.source==="console").reduce((n,e)=>n+e.count,0)>=10 && batch;
      },"bounded warning delivery");
      const eventBatchMs=performance.now()-eventStart;
      assert(!JSON.stringify(seen).includes("SYNTHETIC_DIAGNOSTIC_PRIVATE"));
      add("diagnosticEvents",10);
      await command("performance overview");
      await command("diagnostics refresh");
      const before = performance.now();
      const preview = await command("report preview");
      assert.equal(preview.report.format,"bowl-diagnostics");
      data.diagnosticTimings.push({networkMs,securityMs,performanceMs,eventBatchMs,reportMs:performance.now()-before});
    } finally {
      await command("performance stop");
      await command("diagnostics stop");
      await command("network clear");
    }
    const settled=await command("diagnostics status");
    assert.equal(settled.observing,false);
    assert.equal(settled.sampling,false);
    assert.equal(guest.listenerCount("console-message"),listeners);
    await settings();
    await until(()=>ui('!document.querySelector(".diagnostics")'),"diagnostics closed");
    add("diagnosticCycles");
  }
  async function cycle(i) {
    data.stage = "browsing";
    await browse();
    await samples("browsed");
    data.stage = "sdk";
    await programs();
    await inspectDocument();
    await studio();
    await extensionCycle();
    await diagnosticsCycle();
    await permission();
    await exercise("sdk");
    data.stage = "project";
    const id = await editor();
    data.stage = "terminal";
    const stop = await terminals(i);
    data.stage = "combined";
    assert(await ui('!!document.querySelector(".cm-content")'));
    await exercise("combined");
    assert(await ui('!!document.querySelector(".cm-content")'));
    data.stage = "cleanup";
    await stop();
    await ui(
      "document.querySelector('button[aria-label=\"Close sample\"]').click()",
    );
    await until(
      () => ui('!document.querySelector(".cm-content")'),
      "editor release",
    );
    await focus();
    assert.equal((await project("close", { id })).root, null);
    add("editorClosures");
    await settings();
    await until(
      () =>
        num("FSEventWrap") <= data.baseline.watchers &&
        num("ProcessWrap") <= data.baseline.childHandles,
      "watchers and children released",
    );
    await until(
      () => webContents.getAllWebContents().length === data.baseline.contents,
      "surface count",
    );
    const row = await samples("settled");
    for (const field of [
      "connections",
      "pending",
      "active",
      "draining",
      "queuedBytes",
      "sessions",
      "terminals",
    ])
      assert.equal(row[field], 0, field);
    assert.equal((await call("getState")).tabs.length, 1);
    assert.equal(BrowserWindow.getAllWindows().length, 1);
    assert(row.activity <= 100);
    add("rounds");
    save();
    console.log("MEMORY_ROUND", i, elapsed());
  }
  try {
    data.sdk = [];
    await mode("docked");
    await settings();
    await until(() => !guest.isLoading(), "initial guest");
    data.baseline = await samples("baseline");
    await cycle(0);
    data.warm = await samples("warm");
    const windows = minutes ? 3 : 1;
    let i = 1;
    for (let j = 0; j < windows; j++) {
      const begin = elapsed(),
        before = { ...counts };
      do {
        await cycle(i++);
      } while (elapsed() - begin < (minutes * 60000) / windows);
      const end = await samples("window");
      data.windows.push({
        durationMs: elapsed() - begin,
        end,
        counts: Object.fromEntries(
          Object.keys(counts).map((k) => [k, counts[k] - (before[k] || 0)]),
        ),
      });
      save();
    }
    data.durationMs = data.windows.reduce((s, w) => s + w.durationMs, 0);
    assert(data.durationMs >= minutes * 60000);
    data.stage = "idle";
    for (let j = 0; j < (minutes ? 6 : 1); j++) {
      await delay(5000);
      data.idle = await samples("idle");
    }
    // Only after the natural recovery measurement. Fixed test-only shell diagnostics.
    await debug.sendCommand("HeapProfiler.collectGarbage");
    data.final = await samples("postGC");
    for (const field of [
      "guestListeners",
      "shellListeners",
      "watchers",
      "childHandles",
      "contents",
    ])
      assert(data.final[field] <= data.warm[field], field + " grew");
    assert(
      data.final.mainFD <= data.warm.mainFD + 12,
      "open descriptor growth",
    );
    if (!minutes) {
      // Separate concentrated workloads on the short runner only, after
      // checking the original budget. Keep raw credentials out of diagnostics.
      data.probes = [];
      const probe = async (name, action, times) => {
        const before = inventory();
        for (let i=0; i<times; i++) await action(i);
        const after = inventory();
        data.probes.push({name,times,before,after});
        console.log("FD_PROBE",JSON.stringify(data.probes.at(-1)));
        save();
      };
      await probe("theme only",themes,40);
      for (const variant of ["blank","single","full","single-exit","single-switch","single-painted","painted"]) {
        await probe(variant,()=>roundTrip(variant),60);
      }
      await probe("rapid tab and theme", async () => {
        await roundTrip("full");
        await themes();
      }, 80);
      await probe("rendered tab and theme",browse,80);
      await probe("guest document",i=>guest.loadURL(origin+"/probe-"+(i%6)),400);
      await probe("revocation",permission,12);
      await probe("workspace",async i=>{
        const id=await editor();
        const stop=await terminals(i);
        await stop();
        await focus();await project("close",{id});
        await settings();
      },18);
      await probe("installed",()=>exercise("probe"),2);
      const regionCount = () => inventory()["shared-2097152"] || 0;
      await until(
        () => regionCount() <= (data.final.descriptorClasses["shared-2097152"] || 0),
        "rapid-close shared regions released",
      );
      data.probeRecovery = inventory();
      assert(fs.readdirSync("/proc/self/fd").length <= data.warm.mainFD + 12,
        "descriptor growth after concentrated controls");
    }
    data.outcome = "completed";
    console.log(
      "MEMORY_COMPLETE",
      JSON.stringify({ minutes, counts, durationMs: data.durationMs }),
    );
  } finally {
    save();
    debug.detach();
    fs.rmSync(root, { recursive: true, force: true });
  }
};
