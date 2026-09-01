"""LaunchAgent install/uninstall/status for WAN monitor."""

from __future__ import annotations

import argparse
import plistlib
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
PLIST_NAME = "com.user.wan-monitor.plist"
SOURCE_PLIST = REPO_ROOT / "scripts" / PLIST_NAME
TARGET_PLIST = Path.home() / "Library" / "LaunchAgents" / PLIST_NAME


def _python_module_cmd(config_path: Path | None) -> list[str]:
    cmd = ["python3", "-m", "network_optimization.wan_monitor", "--mode", "watch", "--stdout"]
    if config_path:
        cmd.extend(["--config", str(config_path)])
    return cmd


def install(config_path: Path | None) -> None:
    TARGET_PLIST.parent.mkdir(parents=True, exist_ok=True)
    with SOURCE_PLIST.open("rb") as handle:
        plist = plistlib.load(handle)

    plist["ProgramArguments"] = _python_module_cmd(config_path)
    with TARGET_PLIST.open("wb") as handle:
        plistlib.dump(plist, handle)

    uid = subprocess.check_output(["id", "-u"], text=True).strip()
    subprocess.run(["launchctl", "bootout", f"gui/{uid}", str(TARGET_PLIST)], check=False)
    subprocess.run(["launchctl", "bootstrap", f"gui/{uid}", str(TARGET_PLIST)], check=True)
    print(f"Installed {TARGET_PLIST}")


def uninstall() -> None:
    if TARGET_PLIST.exists():
        uid = subprocess.check_output(["id", "-u"], text=True).strip()
        subprocess.run(["launchctl", "bootout", f"gui/{uid}", str(TARGET_PLIST)], check=False)
        TARGET_PLIST.unlink(missing_ok=True)
        print(f"Removed {TARGET_PLIST}")
    else:
        print("LaunchAgent not installed")


def status() -> None:
    uid = subprocess.check_output(["id", "-u"], text=True).strip()
    result = subprocess.run(
        ["launchctl", "print", f"gui/{uid}/{PLIST_NAME.replace('.plist', '')}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        print(result.stdout)
    else:
        print("WAN monitor LaunchAgent is not loaded")


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage WAN monitor LaunchAgent")
    parser.add_argument("action", choices=["install", "uninstall", "status"])
    parser.add_argument("--config", help="Optional path to wan_monitor.yaml")
    args = parser.parse_args()

    config_path = Path(args.config).expanduser() if args.config else REPO_ROOT / "config" / "wan_monitor.yaml"
    if args.action == "install":
        install(config_path if config_path.exists() else None)
    elif args.action == "uninstall":
        uninstall()
    else:
        status()


if __name__ == "__main__":
    main()
