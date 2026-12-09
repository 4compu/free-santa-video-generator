#!/usr/bin/env python3
"""Make a Santa video from three prompts through a running ComfyUI (no browser needed).

    python scripts/generate.py --says "Ho ho ho! Merry Christmas, Emma!" \
        --voice "a warm, deep, elderly man with a jolly voice" \
        --look "photoreal Santa Claus portrait, white beard, red hat, cozy cabin" --out santa.mp4

Needs ComfyUI running with the models and nodes installed (scripts/setup.py). Standard library only.
"""
import argparse, json, pathlib, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SAYS, VOICE, LOOK, SEEDS, SAVE = "1", "2", "3", ("17", "30", "46"), "47"  # node ids in the API graph


def call(url, data=None):
    req = urllib.request.Request(url, json.dumps(data).encode() if data is not None else None, {"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=60)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--says", help="what Santa says (default: the workflow's example)")
    ap.add_argument("--voice", help="describe Santa's voice, in English")
    ap.add_argument("--look", help="describe the portrait")
    ap.add_argument("--seed", type=int, help="seed for portrait, voice and video (default 42)")
    ap.add_argument("--out", default="santa.mp4", help="where to save the video")
    ap.add_argument("--comfy", default="http://127.0.0.1:8188")
    ap.add_argument("--graph", default=str(ROOT / "workflows" / "santa-generator.api.json"))
    ap.add_argument("--timeout", type=int, default=3600, help="seconds to wait (about 90 s per second of video on an RTX 3090)")
    a = ap.parse_args()

    g = json.loads(pathlib.Path(a.graph).read_text(encoding="utf-8"))
    for node, text in ((SAYS, a.says), (VOICE, a.voice), (LOOK, a.look)):
        if text:
            g[node]["inputs"]["value"] = text
    if a.seed is not None:
        for n in SEEDS:
            g[n]["inputs"]["seed"] = a.seed
    g[SAVE]["inputs"]["filename_prefix"] = "santa/generated"

    try:
        pid = json.load(call(a.comfy + "/prompt", {"prompt": g}))["prompt_id"]
    except urllib.error.HTTPError as e:
        sys.exit("ComfyUI rejected the workflow (missing node or model?):\n" + e.read().decode()[:1500])
    except urllib.error.URLError as e:
        sys.exit(f"Cannot reach ComfyUI at {a.comfy}: {e.reason}. Start it first.")
    print("queued", pid, flush=True)

    t0 = time.time()
    while True:
        h = json.load(call(f"{a.comfy}/history/{pid}"))
        if pid in h:
            break
        if time.time() - t0 > a.timeout:
            sys.exit("timed out; the job may still be running in ComfyUI")
        time.sleep(3)
    st = h[pid]["status"]
    if st["status_str"] != "success":
        errs = [m[1] for m in st["messages"] if m[0] == "execution_error"]
        sys.exit("generation failed: " + json.dumps(errs)[:1500])

    files = [f for v in h[pid]["outputs"].get(SAVE, {}).values() if isinstance(v, list) for f in v if isinstance(f, dict) and "filename" in f]
    if not files:
        sys.exit("finished, but no video in the outputs: " + json.dumps(h[pid]["outputs"])[:500])
    f = files[0]
    q = urllib.parse.urlencode({"filename": f["filename"], "subfolder": f.get("subfolder", ""), "type": f.get("type", "output")})
    out = pathlib.Path(a.out)
    out.write_bytes(call(f"{a.comfy}/view?{q}").read())
    print(f"saved {out} ({out.stat().st_size/1e6:.1f} MB) in {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main()
