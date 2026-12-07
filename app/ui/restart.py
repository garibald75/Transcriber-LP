"""Relaunch the application (used after changing the UI language)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def _forwarded_args(argv: list[str]) -> list[str]:
    # Drop the legacy macOS Finder "-psn_..." process serial number argument.
    return [arg for arg in argv[1:] if not arg.startswith("-psn_")]


def _main_module_name() -> str:
    main = sys.modules.get("__main__")
    spec = getattr(main, "__spec__", None)
    return getattr(spec, "name", "") or ""


def restart_command(
    *,
    frozen: bool | None = None,
    executable: str | None = None,
    argv: list[str] | None = None,
    platform: str | None = None,
    main_module: str | None = None,
) -> list[str] | None:
    """Command that starts a new instance of the app, or None if unknown.

    - PyInstaller macOS bundle: ``open -n <Transcriber-LP.app>`` so the new
      instance starts through LaunchServices like a normal launch.
    - Other PyInstaller builds (Windows/Linux, or a bare macOS executable):
      the frozen executable itself, with the same arguments.
    - Development: ``sys.executable -m <module>`` when started with ``-m``
      (e.g. ``python -m app.main``), else ``sys.executable <script>``.
    """
    frozen = bool(getattr(sys, "frozen", False)) if frozen is None else frozen
    executable = sys.executable if executable is None else executable
    argv = list(sys.argv if argv is None else argv)
    platform = sys.platform if platform is None else platform
    if not executable:
        return None
    extra = _forwarded_args(argv)

    if frozen:
        exe = Path(executable)
        if platform == "darwin":
            bundle = next((parent for parent in exe.parents if parent.suffix == ".app"), None)
            if bundle is not None:
                command = ["/usr/bin/open", "-n", str(bundle)]
                if extra:
                    command += ["--args"] + extra
                return command
        return [str(exe)] + extra

    module = _main_module_name() if main_module is None else main_module
    if module and module != "__main__":
        return [executable, "-m", module] + extra
    script = argv[0] if argv else ""
    if script and Path(script).is_file():
        return [executable, str(Path(script).resolve())] + extra
    return None


def launch_detached(command: list[str]) -> bool:
    """Start ``command`` detached from this process. Returns False on failure."""
    env = dict(os.environ)
    # Ask a PyInstaller bootloader to start fresh instead of treating the new
    # instance as a child of this (soon to exit) process.
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    try:
        cwd = os.getcwd()
    except OSError:
        cwd = None
    kwargs = {
        "cwd": cwd,
        "env": env,
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
        "close_fds": True,
    }
    if os.name == "nt":
        kwargs["creationflags"] = (
            getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        )
    else:
        kwargs["start_new_session"] = True
    try:
        subprocess.Popen(command, **kwargs)
    except (OSError, ValueError):
        return False
    return True
