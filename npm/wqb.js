#!/usr/bin/env node
"use strict";

const { spawnSync } = require("node:child_process");
const { homedir } = require("node:os");
const { join } = require("node:path");

const executable = process.platform === "win32" ? "python.exe" : "bin/python3.13";
const python = join(__dirname, "runtime", executable);
const args = ["-I", "-B", "-X", "utf8", join(__dirname, "launch.py"), "wqb_cli", ...process.argv.slice(2)];
const result = spawnSync(python, args, {
  stdio: "inherit",
  env: {
    ...process.env,
    WQB_HOME: process.env.WQB_HOME || join(homedir(), ".wqb"),
    WQB_INSTALLER: "npm",
  },
});
if (result.error) {
  console.error(result.error.message);
}
process.exitCode = result.status ?? 1;
