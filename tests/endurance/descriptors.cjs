"use strict";
// Retain counts only. Never put paths, FD targets, endpoint addresses or
// command lines into the aggregate report.
const fs = require("node:fs");
function group(target) {
  if (target.startsWith("socket:")) return "socket";
  if (target.startsWith("pipe:")) return "pipe";
  if (target.startsWith("anon_inode:")) {
    return ["eventfd", "eventpoll", "timerfd", "inotify", "signalfd", "pidfd"]
      .find((name) => target.includes(name)) || "otherAnonymous";
  }
  if (target.includes("memfd:")) return "memfd";
  if (target.startsWith("/dev/shm/")) return "shm";
  if (target.startsWith("/dev/pts/")) return "pty";
  if (target.startsWith("/dev/")) return "device";
  if (target.includes("/project/") || target.endsWith("/project")) return "project";
  if (target.includes("/Cache/") || target.includes("Cache_Data")) return "cache";
  if (target.includes("/Code Cache/")) return "codeCache";
  if (target.includes("/profile/")) return "profile";
  if (target.includes("chromium") || target.includes("Chromium")) return "chromium";
  if (target.includes("/fonts/")) return "font";
  if (target.includes("/icons/")) return "icon";
  if (target.includes("/locale")) return "locale";
  if (target.includes(" (deleted)")) return "deleted";
  if (target.startsWith("/usr/")) return "system";
  return "other";
}
module.exports = function inventory() {
  const counts = {};
  for (const fd of fs.readdirSync("/proc/self/fd")) {
    try {
      const file = "/proc/self/fd/" + fd;
      const target = fs.readlinkSync(file);
      const name = group(target);
      if (name === "memfd") {
        const type = ["chromium", "wayland", "shared", "gpu", "mesa", "v8", "mojo", "pulse", "font", "buffer"]
          .find(part => target.toLowerCase().includes(part)) || "anonymous";
        const label = type + "-" + fs.statSync(file).size;
        counts[label] = (counts[label] || 0) + 1;
      }
      counts[name] = (counts[name] || 0) + 1;
    } catch (e) {
      if (e.code !== "ENOENT") throw e;
    }
  }
  return counts;
};
