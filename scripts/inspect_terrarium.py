#!/usr/bin/env python3
"""Inspect ZimaOS through the restricted read-only SSH command; standard library only."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

# Usable directly from the checkout without installation.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from terrarium.diagnostics import diagnose


def fetch(command, known_hosts=None):
    args = ["ssh", "-i", str(Path.home() / ".ssh/terrarium_inspect"),
            "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
            "-o", "StrictHostKeyChecking=yes"]
    if known_hosts:
        args += ["-o", f"UserKnownHostsFile={known_hosts}"]
    args += ["arod7533@zimaos.local", command]
    result = subprocess.run(args, capture_output=True, text=True, timeout=40)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"SSH exited {result.returncode}")
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default="latest", help="latest, status or run UUID")
    parser.add_argument("--known-hosts", help="Existing trusted SSH known_hosts file")
    parser.add_argument("--json", action="store_true", help="Print full private run evidence")
    args = parser.parse_args()
    try:
        target = args.target
        if target in ("latest", "status"):
            status = fetch("status", args.known_hosts)
            if target == "status":
                print(json.dumps(status, indent=2))
                return
            if not status["runs"]:
                print("No runs saved.")
                return
            target = status["runs"][0]["run_id"]
        if not re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", target):
            parser.error("Expected latest, status or a lowercase run UUID")
        run = fetch("run " + target, args.known_hosts)
        # Also diagnose older installed images without changing their stored records.
        run["diagnostics"] = diagnose(run["decisions"], run["spec"].get("max_output_tokens"))
        if args.json:
            print(json.dumps(run, indent=2))
        else:
            print(json.dumps({key: run[key] for key in (
                "run_id", "status", "message", "summary", "diagnostics")}, indent=2))
    except (RuntimeError, subprocess.TimeoutExpired, ValueError) as error:
        parser.exit(1, f"Inspection failed: {error}\n")


if __name__ == "__main__":
    main()
