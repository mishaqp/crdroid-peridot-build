#!/usr/bin/env python3
"""Check upstream refs without cloning ROM sources."""
import json, os, shutil, subprocess, sys
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/crdroidandroid/android.git"
REMOTES = {"crdroid": "https://github.com/", "crdroid-gitlab": "https://gitlab.com/"}
MIN_DISK = 400_000_000_000
MIN_RAM = 64_000_000_000

def resolve(url, ref):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    result = subprocess.run(["git", "ls-remote", "--exit-code", url, ref],
                            env=env, text=True, capture_output=True, timeout=90, check=True)
    matches = [line.split()[0] for line in result.stdout.splitlines()
               if len(line.split()) == 2 and line.split()[1] == ref]
    if len(matches) != 1 or len(matches[0]) != 40:
        raise RuntimeError(f"unresolved ref: {url} {ref}")
    return matches[0]

def check(workspace):
    total = int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines()
                     if line.startswith("MemTotal:"))) * 1024
    disk = shutil.disk_usage(workspace).free
    projects = ET.parse(ROOT / "manifests/peridot.xml").getroot().findall("project")
    refs = [{"path": ".repo/manifests", "url": UPSTREAM, "ref": "refs/heads/17.0"}]
    for p in projects:
        refs.append({"path": p.attrib["path"], "url": REMOTES[p.attrib["remote"]] + p.attrib["name"] + ".git",
                     "ref": p.attrib["revision"]})
    errors = []
    for ref in refs:
        try:
            ref["sha"] = resolve(ref["url"], ref["ref"])
            print(f"{ref['sha']}  {ref['path']}", flush=True)
        except (subprocess.SubprocessError, RuntimeError) as e:
            errors.append(str(e))
            print(f"UNAVAILABLE {ref['path']}: {e}", file=sys.stderr)
    report = {"disk_free_bytes": disk, "ram_bytes": total, "cpus": os.cpu_count(),
              "min_disk_bytes": MIN_DISK, "min_ram_bytes": MIN_RAM,
              "resources_ready": disk >= MIN_DISK and total >= MIN_RAM,
              "sources_ready": not errors, "refs": refs, "errors": errors}
    return report

if __name__ == "__main__":
    report = check(Path.cwd())
    (ROOT / "preflight.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "refs"}, indent=2))
    sys.exit(0 if report["sources_ready"] else 1)
