import { execSync } from "node:child_process";

const port = Number(process.argv[2] || 5180);

function freePortWindows(targetPort) {
  let output = "";
  try {
    output = execSync("netstat -ano -p tcp", { encoding: "utf8" });
  } catch {
    return;
  }

  const lines = output.split(/\r?\n/);
  const pids = new Set();

  for (const line of lines) {
    if (!line.includes("LISTENING")) continue;
    if (!line.includes(`:${targetPort}`)) continue;
    const parts = line.trim().split(/\s+/);
    const pid = parts[parts.length - 1];
    if (pid && /^\d+$/.test(pid)) {
      pids.add(pid);
    }
  }

  for (const pid of pids) {
    try {
      execSync(`taskkill /PID ${pid} /F`, { stdio: "ignore" });
      console.log(`Freed port ${targetPort} by stopping PID ${pid}`);
    } catch {
      // Ignore failures and continue.
    }
  }
}

function freePortUnix(targetPort) {
  try {
    const output = execSync(`lsof -ti tcp:${targetPort}`, { encoding: "utf8" }).trim();
    if (!output) return;
    for (const pid of output.split(/\r?\n/)) {
      if (!pid) continue;
      try {
        execSync(`kill -9 ${pid}`, { stdio: "ignore" });
        console.log(`Freed port ${targetPort} by stopping PID ${pid}`);
      } catch {
        // Ignore failures and continue.
      }
    }
  } catch {
    // No process using the port.
  }
}

if (Number.isNaN(port) || port <= 0) {
  process.exit(0);
}

if (process.platform === "win32") {
  freePortWindows(port);
} else {
  freePortUnix(port);
}
