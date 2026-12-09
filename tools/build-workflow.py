#!/usr/bin/env python3
"""Generate workflows/santa-generator.json.

    python tools/build-workflow.py                  # writes workflows/santa-generator.json
    python tools/build-workflow.py --api out.json   # also an API-format graph (headless testing)

Step 1 (this file) defines the graph once and writes a draft. Step 2 (finalize-workflow.mjs) opens
the draft in a headless Chrome against your running ComfyUI so the real frontend sets every widget
by name, sizes and lays out the nodes, fits the groups and saves the file. That is why this needs a
running ComfyUI with the custom nodes, Node.js 22+ and Google Chrome. If either is missing the draft
is written instead (it loads, but widget values/layout may be off).
"""
import argparse, json, pathlib, shutil, subprocess, tempfile, urllib.request

COMFY = "http://127.0.0.1:8188"
ROOT = pathlib.Path(__file__).resolve().parent.parent
MODELS = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))["models"]


def model(key):
    """Loader widget value for a model in manifest.json: its path below the ComfyUI/models/<folder>/ directory."""
    return MODELS[key]["dest"].split("/", 1)[1]
PRIMS = {"INT", "FLOAT", "STRING", "BOOLEAN", "COMBO"}

DEFAULT_SAYS = "Ho ho ho! Merry Christmas, Emma! I have heard that you were very kind this year, and I am so proud of you."
DEFAULT_VOICE = "A warm, deep, elderly man with a jolly, grandfatherly voice, speaking slowly and kindly"
DEFAULT_LOOK = ("Photorealistic portrait of Santa Claus, an elderly man with a full white beard, round glasses and a "
                "red velvet hat with white fur trim, warm smile, looking straight at the camera, cozy log cabin "
                "interior with a Christmas tree, soft warm window light, head and shoulders, vertical 3:4 photo")
VIDEO_PROMPT = "An elderly man speaks warmly to the camera with natural facial expressions and gentle head movement."

# Groups, in layout order: key, title, colour
GROUPS = [
    ("prompts", "0 · Your three prompts", "#3f789e"),
    ("portrait", "1 · Santa portrait  (FLUX.3 Klein)", "#8A8"),
    ("voice", "2 · Santa's voice  (VoxCPM2)", "#b58b2a"),
    ("video", "3 · Santa video  (LongCat-Video-Avatar 1.6)", "#a1309b"),
]


def graph(args):
    """Nodes: id, type, title, widgets (by name), links (input -> (source id, slot)), group, column, minimum size."""
    G = []
    def n(i, t, title, widgets=None, links=None, grp="", col=0, size=(300, 100)):
        G.append(dict(id=i, type=t, title=title, widgets=widgets or {}, links=links or {}, grp=grp, col=col, size=size))

    # 0 · the three prompts
    n(1, "PrimitiveStringMultiline", "1 · What Santa says", {"value": DEFAULT_SAYS}, grp="prompts", size=(470, 120))
    n(2, "PrimitiveStringMultiline", "2 · Santa's voice (describe it)", {"value": DEFAULT_VOICE}, grp="prompts", size=(470, 100))
    n(3, "PrimitiveStringMultiline", "3 · Santa's look (describe the image)", {"value": DEFAULT_LOOK}, grp="prompts", size=(470, 170))

    # 1 · portrait (FLUX.3 Klein)
    n(10, "UNETLoader", "FLUX.3 Klein (INT8)", {"unet_name": model("flux_unet"), "weight_dtype": "default"}, grp="portrait", col=0, size=(340, 90))
    n(11, "CLIPLoader", "Text encoder (Qwen3-VL 4B)", {"clip_name": model("flux_text"), "type": "flux3", "device": "default"}, grp="portrait", col=0, size=(340, 120))
    n(12, "VAELoader", "VAE", {"vae_name": model("flux_vae")}, grp="portrait", col=0, size=(340, 70))
    n(13, "ModelSamplingFlux", "Sampling shift", {"max_shift": 2.77259, "base_shift": 2.77259, "width": args.img_w, "height": args.img_h}, {"model": (10, 0)}, grp="portrait", col=1, size=(300, 130))
    n(14, "CLIPTextEncode", "Image prompt", {}, {"clip": (11, 0), "text": (3, 0)}, grp="portrait", col=1, size=(300, 100))
    n(15, "CLIPTextEncode", "Negative (empty)", {"text": ""}, {"clip": (11, 0)}, grp="portrait", col=1, size=(300, 90))
    n(16, "EmptyFlux2LatentImage", "Image size", {"width": args.img_w, "height": args.img_h, "batch_size": 1}, grp="portrait", col=1, size=(300, 110))
    n(17, "KSampler", "Sampler", {"seed": args.seed, "steps": 16, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0},
      {"model": (13, 0), "positive": (14, 0), "negative": (15, 0), "latent_image": (16, 0)}, grp="portrait", col=2, size=(300, 280))
    n(18, "VAEDecode", "Decode", {}, {"samples": (17, 0), "vae": (12, 0)}, grp="portrait", col=2, size=(300, 50))
    n(19, "PreviewImage", "Santa portrait", {}, {"images": (18, 0)}, grp="portrait", col=2, size=(300, 340))

    # 2 · voice (VoxCPM2)
    n(30, "VoxCPM_TTS", "Santa voice (VoxCPM2)",
      {"model_name": "VoxCPM2", "lora_name": "None", "cfg": 2.0, "steps": 10, "normalize_text": False,
       "seed": args.seed, "force_offload": True, "device": "cuda", "dtype": "auto"},
      {"text": (1, 0), "voice_design": (2, 0)}, grp="voice", size=(440, 330))
    n(31, "PreviewAudio", "Listen to Santa", {}, {"audio": (30, 0)}, grp="voice", size=(440, 110))

    # 3 · video (LongCat-Video-Avatar 1.6)
    n(40, "LongCatAvatarModelLoader", "LongCat Avatar 1.6 (W6A8)", {"unet_name": model("longcat_model")}, grp="video", col=0, size=(380, 80))
    n(41, "CLIPLoader", "Text encoder (UMT5)", {"clip_name": args.umt5, "type": "wan", "device": "default"}, grp="video", col=0, size=(380, 120))
    n(42, "CLIPTextEncode", "Motion prompt", {"text": VIDEO_PROMPT}, {"clip": (41, 0)}, grp="video", col=0, size=(380, 120))
    n(43, "VAELoader", "VAE (Wan 2.1)", {"vae_name": model("wan_vae")}, grp="video", col=0, size=(380, 70))
    n(44, "AudioEncoderLoader", "Audio encoder (Whisper)", {"audio_encoder_name": model("whisper")}, grp="video", col=0, size=(380, 70))
    n(45, "LongCatAvatarAudioEncode", "Audio features", {}, {"audio_encoder": (44, 0), "audio": (30, 0)}, grp="video", col=1, size=(340, 80))
    n(46, "LongCatAvatarVideo", "Santa video",
      {"dmd_lora": model("longcat_dmd"),
       "opsd_lora": model("longcat_opsd"),
       "seed": args.seed, "width": args.vid_w, "height": args.vid_h, "max_segments": 0, "sampler_name": "euler",
       "mix_steps": 4, "mix_alpha": 1.0, "ref_img_index": 10, "encoder": "auto"},
      {"model": (40, 0), "positive": (42, 0), "vae": (43, 0), "audio_features": (45, 0), "audio": (30, 0), "start_image": (18, 0)},
      grp="video", col=1, size=(340, 400))
    n(47, "SaveVideo", "Final video", {"filename_prefix": "santa/video"}, {"video": (46, 0)}, grp="video", col=2, size=(440, 420))
    return G


NOTE = """# Free Santa Video Generator

Type **three prompts** (left), press **Run**, get a lip-synced Santa video.

1. **What Santa says** - the words. Any of 30+ languages (EN, FR, ES, DE, NL...).
2. **Santa's voice** - describe it in plain English (VoxCPM2 voice design).
3. **Santa's look** - describe the portrait.

Models load and unload one stage at a time (portrait -> voice -> video). Voice design can vary between runs: change the seed or re-run until you like it. Expect about 15 minutes for 10 seconds of video on an RTX 3090.

## Model links (put in ComfyUI/models/...)
- FLUX.3 Klein (gated, accept the license): [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy)
- LongCat Avatar 1.6: [PedroMarinhoDev/LongCat-Video-Avatar-1.6-ComfyUI](https://huggingface.co/PedroMarinhoDev/LongCat-Video-Avatar-1.6-ComfyUI), UMT5 + VAE from [Comfy-Org](https://huggingface.co/Comfy-Org)
- VoxCPM2: [openbmb/VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) (downloads itself on first run)
- Easiest: `python scripts/setup.py --comfyui <your ComfyUI>`
- Custom nodes: ComfyUI-VoxCPM, ComfyUI-LongCat-Avatar
"""


# ----------------------------------------------------------------- builders --
def object_info(types):
    return {t: json.load(urllib.request.urlopen(f"{COMFY}/object_info/{t}"))[t] for t in types}


def input_specs(info):
    out = []
    for sec in ("required", "optional"):
        for name, v in info["input"].get(sec, {}).items():
            t = v[0]
            extra = v[1] if len(v) > 1 else {}
            out.append((name, "widget" if isinstance(t, list) or t in PRIMS else "link", extra, t))
    return out


def build(args):
    G = graph(args)
    OI = object_info({g["type"] for g in G})
    api = {}
    for g in G:
        inputs = dict(g["widgets"])
        for k, (s, o) in g["links"].items():
            inputs[k] = [str(s), o]
        if g["type"] == "SaveVideo":
            inputs = {"video": inputs["video"], "filename_prefix": g["widgets"]["filename_prefix"], "format": "auto", "format.codec": "auto"}
        api[str(g["id"])] = {"class_type": g["type"], "inputs": inputs, "_meta": {"title": g["title"]}}

    # ---- draft UI graph (finalize-workflow.mjs fixes widgets and layout in the real frontend)
    ui_links, link_id, out_links = {}, 0, {}
    for g in G:
        for k, (s, o) in g["links"].items():
            link_id += 1
            ui_links[(g["id"], k)] = link_id
            out_links.setdefault((s, o), []).append(link_id)
    nodes = []
    for idx, g in enumerate(G):
        info = OI[g["type"]]
        inputs, wv = [], []
        for name, kind, extra, t in input_specs(info):
            lid = ui_links.get((g["id"], name))
            if kind == "link":
                inputs.append({"name": name, "type": t, "link": lid})
            else:
                if lid is not None:
                    inputs.append({"name": name, "type": "COMBO" if isinstance(t, list) else t, "widget": {"name": name}, "link": lid})
                wv.append(g["widgets"].get(name, extra.get("default")))
        outs = [{"name": o, "type": ot, "links": out_links.get((g["id"], i)) or None, "slot_index": i}
                for i, (o, ot) in enumerate(zip(info.get("output_name", []), info.get("output", [])))]
        nodes.append({"id": g["id"], "type": g["type"], "pos": [idx * 20, idx * 20], "size": list(g["size"]), "flags": {}, "order": idx, "mode": 0,
                      "inputs": inputs, "outputs": outs, "title": g["title"], "properties": {"Node name for S&R": g["type"]}, "widgets_values": wv})
    nodes.append({"id": 99, "type": "MarkdownNote", "pos": [0, -500], "size": [820, 420], "flags": {}, "order": 99, "mode": 0, "inputs": [], "outputs": [],
                  "title": "Read me", "properties": {}, "widgets_values": [NOTE], "color": "#432", "bgcolor": "#653"})
    byid = {x["id"]: x for x in nodes}
    links = []
    for (tid, k), lid in ui_links.items():
        s, o = [g for g in G if g["id"] == tid][0]["links"][k]
        slot = [i for i, inp in enumerate(byid[tid]["inputs"]) if inp["name"] == k][0]
        links.append([lid, s, o, tid, slot, byid[s]["outputs"][o]["type"]])
    links.sort()
    groups = [{"id": i + 1, "title": t, "bounding": [0, 0, 100, 100], "color": c, "font_size": 24, "flags": {}} for i, (_, t, c) in enumerate(GROUPS)]
    draft = {"id": "00000000-0000-4000-8000-000000000000", "revision": 0, "last_node_id": 99, "last_link_id": link_id, "nodes": nodes, "links": links,
             "groups": groups, "definitions": {"subgraphs": []}, "config": {}, "extra": {}, "version": 0.4}
    spec = {"nodes": {str(g["id"]): {"widgets": g["widgets"], "grp": g["grp"], "col": g["col"], "size": g["size"]} for g in G},
            "groups": [k for k, _, _ in GROUPS], "note": 99}
    return draft, spec, api


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", help="also write an API-format graph here")
    ap.add_argument("--out", default=str(ROOT / "workflows" / "santa-generator.json"))
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--img-w", type=int, default=768)
    ap.add_argument("--img-h", type=int, default=1024)
    ap.add_argument("--vid-w", type=int, default=576)
    ap.add_argument("--vid-h", type=int, default=768)
    ap.add_argument("--umt5", default=model("umt5"))
    a = ap.parse_args()
    draft, spec, api = build(a)
    out = pathlib.Path(a.out)
    node, chrome = shutil.which("node"), shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if node and chrome:
        with tempfile.TemporaryDirectory() as td:
            d, s = pathlib.Path(td) / "draft.json", pathlib.Path(td) / "spec.json"
            d.write_text(json.dumps(draft), encoding="utf-8")
            s.write_text(json.dumps(spec), encoding="utf-8")
            cmd = [node, str(ROOT / "tools" / "finalize-workflow.mjs"), str(d), str(s), str(out), chrome, COMFY]
            subprocess.run(cmd, check=True)
    else:
        out.write_text(json.dumps(draft, indent=1, ensure_ascii=False), encoding="utf-8")
        print("WARNING: node/chrome not found, wrote the unfinished draft (widget values and layout may be off).")
    print("wrote", out)
    if a.api:
        pathlib.Path(a.api).write_text(json.dumps(api, indent=1), encoding="utf-8")
        print("wrote", a.api)


if __name__ == "__main__":
    main()
