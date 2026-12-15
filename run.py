#!/usr/bin/env python3
"""Small helper to install dependencies and start the FarmMarket frontend."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parent


def ensure_npm() -> str:
    npm = shutil.which("npm")
    if npm:
        return npm

    for candidate in [
        r"C:\Program Files\nodejs\npm.cmd",
        r"C:\Program Files (x86)\nodejs\npm.cmd",
    ]:
        if os.path.exists(candidate):
            return candidate

    raise RuntimeError("npm is not installed or not on PATH. Install Node.js and try again.")


def run_command(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> None:
    print(f"Running: {' '.join(command)}")
    result = subprocess.run(command, cwd=str(cwd), env=env, check=False)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def ensure_dependencies(root: Path, npm_cmd: str) -> None:
    package_json = root / "package.json"
    if not package_json.exists():
        raise FileNotFoundError(f"No package.json found in {root}")

    if not (root / "node_modules").exists():
        print("Dependencies are missing. Installing npm packages...")
        run_command([npm_cmd, "install", "--no-fund", "--no-audit"], cwd=root)


def start_dev_server(root: Path, npm_cmd: str, host: str, port: int) -> None:
    env = os.environ.copy()
    env.setdefault("BROWSER", "none")
    print(f"Starting FarmMarket frontend on http://{host}:{port}")
    process = subprocess.Popen(
        [npm_cmd, "run", "dev", "--", "--host", host, "--port", str(port)],
        cwd=str(root),
        env=env,
    )

    try:
        process.wait()
    except KeyboardInterrupt:
        print("\nStopping the development server...")
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()


def build_project(root: Path, npm_cmd: str) -> None:
    print("Building the FarmMarket app for production...")
    run_command([npm_cmd, "run", "build"], cwd=root)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run or build the FarmMarket React app.")
    parser.add_argument("--host", default="0.0.0.0", help="Host interface for the dev server")
    parser.add_argument("--port", type=int, default=3000, help="Port for the dev server")
    parser.add_argument("--build", action="store_true", help="Build the app instead of launching the dev server")
    parser.add_argument("--install", action="store_true", help="Install npm dependencies before running")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = project_root()
    npm_cmd = ensure_npm()

    if args.install or not (root / "node_modules").exists():
        ensure_dependencies(root, npm_cmd)

    if args.build:
        build_project(root, npm_cmd)
        return

    start_dev_server(root, npm_cmd, args.host, args.port)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting FarmMarket runner.")
        sys.exit(0)
    except Exception as exc:  # pragma: no cover - user-facing CLI error path
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
