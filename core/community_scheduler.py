"""Per-user Task Scheduler and systemd timers for the forum sync worker."""
from __future__ import annotations

import math
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

UNIT = "wqb-community-auto-sync"


def _worker() -> list[str]:
    python = Path(sys.executable)
    if sys.platform == "win32" and python.with_name("pythonw.exe").is_file():
        python = python.with_name("pythonw.exe")
    flags = ["-I"] if sys.flags.isolated else []
    launcher = str(Path(os.environ["WQB_NPM_ROOT"]) / "launch.py") if "WQB_NPM_ROOT" in os.environ else "-m"
    return [str(python), *flags, "-B", "-X", "utf8", launcher, "wqb_cli.core.community_auto_sync"]


def _working_directory() -> str:
    return os.environ.get("WQB_NPM_ROOT") or str(Path(__file__).resolve().parents[2])


def _run(command: list[str], **env: str) -> str:
    result = subprocess.run(command, env={**os.environ, **env}, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or f"{command[0]} exited with {result.returncode}")
    return result.stdout.strip()


_WINDOWS = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$user = [Security.Principal.WindowsIdentity]::GetCurrent()
$name = 'WQB Community Auto Sync ' + $user.User.Value
$task = Get-ScheduledTask -TaskPath '\' | Where-Object TaskName -eq $name
if ($env:WQB_ACTION -eq 'disable') {
    if ($task) { $task | Unregister-ScheduledTask -Confirm:$false }
    return
}
if ($env:WQB_ACTION -eq 'enable') {
    $action = New-ScheduledTaskAction -Execute $env:WQB_EXE -Argument $env:WQB_ARGS -WorkingDirectory $env:WQB_CWD
    if ($env:WQB_UNATTENDED -eq '1') {
        $wake = New-ScheduledTaskTrigger -AtStartup
        $wake.Delay = 'PT1M'
        $credential = Get-Credential -UserName $user.Name -Message 'Windows account for WQB forum sync before sign-in'
        if (!$credential -or $credential.UserName -ne $user.Name) { throw 'Current Windows account required' }
        $account = @{User=$user.Name; Password=$credential.GetNetworkCredential().Password}
    } else {
        $wake = New-ScheduledTaskTrigger -AtLogOn -User $user.Name
        $account = @{Principal=(New-ScheduledTaskPrincipal -UserId $user.Name -LogonType Interactive)}
    }
    if ($env:WQB_AT) {
        $timer = New-ScheduledTaskTrigger -Daily -At ([datetime]::ParseExact($env:WQB_AT, 'HH:mm', $null))
    } else {
        $period = [timespan]::FromMinutes([int]$env:WQB_MINUTES)
        $timer = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval $period
        $timer.StartBoundary = $env:WQB_START
    }
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew `
        -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([timespan]::Zero)
    $task = Register-ScheduledTask -TaskName $name -Action $action -Trigger @($wake,$timer) `
        @account -Settings $settings -Force
}
if ($task) { $task.State.ToString() } else { 'Missing' }
"""


def _windows(action: str, plan: dict) -> bool:
    executable, *arguments = _worker()
    start = datetime.fromtimestamp(plan.get("due", 0), timezone.utc)
    state = _run(
        ["powershell.exe", "-NoProfile", "-Command", _WINDOWS],
        WQB_ACTION=action, WQB_EXE=executable, WQB_ARGS=subprocess.list2cmdline(arguments),
        WQB_UNATTENDED="1" if plan.get("unattended") else "0",
        WQB_CWD=_working_directory(), WQB_AT=plan.get("at") or "",
        WQB_MINUTES=str(plan.get("minutes") or ""), WQB_START=start.strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    return state in {"Ready", "Running", "Queued"}


def _calendar(plan: dict) -> str:
    if plan.get("at"):
        return f"*-*-* {plan['at']}:00"
    # A calendar repeats at midnight. For intervals that cross it unevenly,
    # wake on the common grid and let the worker check the persisted deadline.
    start = datetime.fromtimestamp(plan["due"], timezone.utc)
    minutes = plan["minutes"]
    if minutes % 60 == 0:
        hours = math.gcd(minutes // 60, 24)
        hour = str(start.hour) if hours == 24 else f"{start.hour % hours}/{hours}"
        return f"*-*-* {hour}:{start.minute:02}:{start.second:02} UTC"
    step = math.gcd(minutes, 60)
    return f"*-*-* *:{start.minute % step}/{step}:{start.second:02} UTC"


def _quote(value: str) -> str:
    return '"' + value.replace('\\', '\\\\').replace('"', '\\"').replace('%', '%%').replace('$', '$$') + '"'


def _linux(action: str, plan: dict) -> bool:
    directory = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "systemd/user"
    timer = directory / f"{UNIT}.timer"
    service = directory / f"{UNIT}.service"
    systemctl = ["systemctl", "--user"]
    if action == "status":
        if not timer.exists():
            return False
        states = _run([*systemctl, "show", timer.name, "-p", "ActiveState", "-p", "UnitFileState"])
        return {"ActiveState=active", "UnitFileState=enabled"}.issubset(states.splitlines())
    if action == "disable":
        if not timer.exists() and not service.exists():
            return False
        _run([*systemctl, "disable", "--now", timer.name])
        timer.unlink(missing_ok=True)
        service.unlink(missing_ok=True)
        _run([*systemctl, "daemon-reload"])
        return False

    if plan["unattended"]:
        linger = _run(["loginctl", "show-user", str(os.getuid()), "--property=Linger", "--value"])
        if linger != "yes":
            raise RuntimeError("For sync before sign-in, run 'loginctl enable-linger' for your user, then retry")
    directory.mkdir(parents=True, exist_ok=True)
    command = " ".join(map(_quote, _worker()))
    cwd = _working_directory().replace("%", "%%")
    files = {
        service: f"[Service]\nType=oneshot\nWorkingDirectory={cwd}\nExecStart={command}\n",
        timer: (f"[Timer]\nOnCalendar={_calendar(plan)}\nOnStartupSec=30s\n"
                "Persistent=true\nAccuracySec=1s\n\n[Install]\nWantedBy=timers.target\n"),
    }
    previous = {file: file.read_bytes() if file.exists() else None for file in files}
    try:
        for file, content in files.items():
            file.write_text(content, encoding="utf-8")
        _run([*systemctl, "daemon-reload"])
        _run([*systemctl, "enable", timer.name])
        _run([*systemctl, "restart", timer.name])
    except Exception:
        for file, content in previous.items():
            if content is None:
                file.unlink(missing_ok=True)
            else:
                file.write_bytes(content)
        if previous[timer] is None:
            (directory / "timers.target.wants" / timer.name).unlink(missing_ok=True)
        else:
            _run([*systemctl, "daemon-reload"])
            _run([*systemctl, "restart", timer.name])
        raise
    return True


def scheduler(action: str, plan: dict) -> bool:
    if sys.platform == "win32":
        return _windows(action, plan)
    if sys.platform == "linux":
        return _linux(action, plan)
    raise RuntimeError("Community auto-sync requires Windows Task Scheduler or Linux systemd --user")
