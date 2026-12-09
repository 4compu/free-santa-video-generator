#!/usr/bin/env python3
"""Check your machine, then set up an existing ComfyUI for the Santa workflow.

    python scripts/setup.py --check                          # GPU, VRAM, disk, tools; changes nothing
    python scripts/setup.py --comfyui /path/to/ComfyUI       # nodes + dependencies + models + workflow
    python scripts/setup.py --comfyui ... --dry-run          # show what it would do
    python scripts/setup.py --comfyui ... --skip-models      # everything except the ~35 GB of models

What it installs is listed in manifest.json (tested node commits, model files and their sources).
FLUX.3 Klein is gated: accept its license at
https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy and give a read token through the
HF_TOKEN environment variable (or `hf auth login`). Nothing is redistributed by this repository,
and torch is never touched. Restart ComfyUI afterwards.
"""
import argparse, json, os, pathlib, shutil, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
SKIP_DEPS = ("torch", "torchaudio")


def run(cmd, dry, **kw):
    print("  $", " ".join(map(str, cmd)))
    if not dry:
        subprocess.run(cmd, check=True, **kw)


def check(path="."):
    """Read-only hardware report. Returns True if nothing blocking was found."""
    def out(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=15).stdout.strip()
        except Exception:
            return ""
    ok = True
    print(f"Python {sys.version.split()[0]}")
    gpu = out(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
    print("GPU:", gpu or "NOT FOUND (an NVIDIA GPU is required)")
    if gpu:
        mib = int(gpu.splitlines()[0].split(",")[1].strip().split()[0])
        print(f"VRAM: {mib / 1024:.0f} GB ->", "16 GB or more: the tested range" if mib >= 15500 else "below 16 GB: not tested")
    else:
        ok = False
    for tool in ("ffmpeg", "git"):
        found = shutil.which(tool)
        print(f"{tool}:", found or "MISSING")
        ok &= bool(found)
    need = sum(m["gb"] for m in M["models"].values()) + sum(m["gb"] for m in M["downloaded_by_node"])
    free = shutil.disk_usage(path).free / 2**30
    print(f"Disk: {free:.0f} GB free here, about {need:.0f} GB needed for models")
    return ok


def token():
    p = pathlib.Path.home() / ".cache" / "huggingface" / "token"
    return os.environ.get("HF_TOKEN") or (p.read_text().strip() if p.exists() else None)


def install_nodes(comfy, dry):
    for name, n in M["nodes"].items():
        d = comfy / "custom_nodes" / name
        if d.exists():
            print(f"  {name}: already there, leaving it alone")
            continue
        run(["git", "clone", n["repo"], str(d)], dry)
        run(["git", "-C", str(d), "checkout", n["commit"]], dry)


def install_deps(comfy, py, dry):
    reqs = []
    for name in M["nodes"]:
        f = comfy / "custom_nodes" / name / "requirements.txt"
        if f.exists():
            reqs += [l.strip() for l in f.read_text().splitlines()
                     if l.strip() and not l.startswith("#") and not l.lower().startswith(SKIP_DEPS)]

    def missing(req):
        name = req.split(">")[0].split("=")[0].split("<")[0].split("[")[0].strip()
        probe = f"import importlib.metadata as m; m.version({name!r})"
        return subprocess.run([py, "-c", probe], capture_output=True).returncode != 0
    todo = [r for r in reqs if missing(r)]
    print(f"  already installed: {len(reqs) - len(todo)}, missing: {len(todo)}")
    if not todo:
        return
    # --no-deps: add only these packages, never let them change the rest of the environment
    if subprocess.run([py, "-m", "pip", "--version"], capture_output=True).returncode == 0:
        run([py, "-m", "pip", "install", "--no-deps", *todo], dry)
    elif shutil.which("uv"):
        run(["uv", "pip", "install", "--python", py, "--no-deps", *todo], dry)
    else:
        sys.exit("Neither pip nor uv is available for " + py)


def download_models(comfy, dry):
    tok = token()
    base = comfy / "models"
    print(f"  about {sum(m['gb'] for m in M['models'].values()):.0f} GB, plus ~{sum(m['gb'] for m in M['downloaded_by_node']):.1f} GB "
          f"that {', '.join(d['name'] for d in M['downloaded_by_node'])} fetches itself on first run")
    for m in M["models"].values():
        dest = base / m["dest"]
        if dest.exists():
            print(f"  have  {dest.name}")
            continue
        url = f"https://huggingface.co/{m['repo']}/resolve/main/{m['file']}"
        print(f"  {'would get' if dry else 'get'}  ~{m['gb']} GB  {url}")
        if dry:
            continue
        if m.get("gated") and not tok:
            sys.exit("This file is gated: accept the FLUX.3 Klein license and set HF_TOKEN first.")
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"} if tok else {})
        with urllib.request.urlopen(req) as r, open(str(dest) + ".part", "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        os.replace(str(dest) + ".part", dest)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--comfyui", default=os.environ.get("COMFYUI_DIR"), help="ComfyUI folder (or set COMFYUI_DIR)")
    ap.add_argument("--python", help="ComfyUI's Python (default: <comfyui>/.venv/bin/python, else this one)")
    ap.add_argument("--check", action="store_true", help="only report GPU, VRAM, disk and tools")
    ap.add_argument("--dry-run", action="store_true", help="print what would happen, change nothing")
    ap.add_argument("--skip-models", action="store_true")
    a = ap.parse_args()

    if a.check:
        sys.exit(0 if check() else 1)
    if not a.comfyui or not (pathlib.Path(a.comfyui) / "main.py").exists():
        sys.exit("Pass --comfyui /path/to/ComfyUI (the folder that contains main.py), or use --check.")
    comfy = pathlib.Path(a.comfyui).expanduser().resolve()
    py = a.python or next((str(p) for p in (comfy / ".venv/bin/python", comfy / "venv/bin/python", comfy / ".venv/Scripts/python.exe") if p.exists()), sys.executable)
    print(f"ComfyUI: {comfy}   (tested with {M['tested_with']['comfyui']})\nPython : {py}\n")

    print("[1/5] Machine")
    check(comfy)
    print("\n[2/5] Custom nodes")
    install_nodes(comfy, a.dry_run)
    print("\n[3/5] Python dependencies (torch is never touched)")
    install_deps(comfy, py, a.dry_run)
    print("\n[4/5] Models")
    if a.skip_models:
        print("  skipped")
    else:
        download_models(comfy, a.dry_run)
    print("\n[5/5] Workflow")
    dst = comfy / "user" / "default" / "workflows"
    print(f"  copy workflows/santa-generator.json -> {dst}/free-santa-generator.json")
    if not a.dry_run:
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "workflows" / "santa-generator.json", dst / "free-santa-generator.json")
    print("\nDone. Restart ComfyUI, open 'free-santa-generator', or run: python scripts/generate.py --help")


if __name__ == "__main__":
    main()
