# Instructions for AI coding agents

This repo is one ComfyUI workflow: three text prompts (what Santa says, his voice, his look) in, a lip-synced Santa video out. Everything runs locally. Help the user install it, run it, or change it, and follow the rules below.

## Set up (existing ComfyUI, NVIDIA GPU, about 45 GB free disk)

```bash
python scripts/setup.py --check                                # GPU, VRAM, disk, tools (read-only)
python scripts/setup.py --comfyui /path/to/ComfyUI --dry-run   # show what it would do
python scripts/setup.py --comfyui /path/to/ComfyUI             # nodes + deps + models + workflow
```

- `FLUX.3 Klein` is gated. The user must accept the license at https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy and provide a read token as `HF_TOKEN` (or `hf auth login`). Without it that download returns 403. Never ask the user to paste a token into chat, never write one to a file in this repo.
- `setup.py` never touches torch and installs missing Python packages with `--no-deps`. Restart ComfyUI afterwards.
- No ComfyUI yet? Install it from https://github.com/comfyanonymous/ComfyUI first, then run the commands above.

## Generate (headless, ComfyUI running)

```bash
python scripts/generate.py --says "Ho ho ho! Merry Christmas, Emma!" \
  --voice "a warm, deep, elderly man with a jolly voice" \
  --look "photoreal Santa Claus portrait, white beard, red hat, cozy cabin" --out santa.mp4
```

Expect about 90 s of compute per second of video on an RTX 3090 (see README for measured numbers). Run it in the background and poll; do not time out early.

## Files

| Path | What |
|---|---|
| `workflows/santa-generator.json` | The workflow users open in ComfyUI (UI format, grouped) |
| `workflows/santa-generator.api.json` | Same graph in API format, used by `scripts/generate.py` (node ids 1, 2, 3 are the prompts) |
| `tools/build-workflow.py` | Dev tool: generates both JSON files from one definition (model names from `manifest.json`). Needs a running ComfyUI with the nodes, Node 22+ and Chrome. Change the graph here, not in the JSON |
| `tools/screenshot-workflow.mjs` | Dev tool: real editor screenshot of the workflow (`node tools/screenshot-workflow.mjs workflows/santa-generator.json out.png`) |
| `Dockerfile`, `docker-compose.yml`, `docker/entrypoint.sh` | Optional container path (`docker compose up --build`). Reads versions from `manifest.json`; models live in the mounted `./models`, `HF_TOKEN` is passed at run time. Untested beyond lint, see `TESTING.md` |
| `manifest.json` | The single list of model files (source, size, gated), tested node commits and the tested ComfyUI version. `setup.py`, the workflow builder and the tests all read it |
| `scripts/setup.py` | `--check` hardware report, or the full install into an existing ComfyUI |
| `docs/` | GitHub Pages site (static HTML, no build step). English at `docs/index.html`, translations in `docs/{fr,es,de,nl}/` plus `README.<lang>.md`: keep them in step with the English text and `docs/sitemap.xml` |
| README videos | Hosted by GitHub, not in git: uploaded with `gh issue comment 1 --attach <file.mp4>` (gh 2.99 or newer) and the returned URL pasted on its own line. Originals: `docs/assets/languages/` and `docs/assets/santa-demo-en.mp4` |
| `TESTING.md` | What has actually been run. Update it with every new claim |

## Rules

- **Never claim anything untested.** Every number, language and GPU claim in the README must be in `TESTING.md` with how it was measured. Unverified things stay labelled unverified.
- **Do not commit model weights, tokens or personal data.** `python -m unittest discover tests` must pass before committing (it validates the workflows, checks they match `manifest.json`, and scans for secrets).
- After changing the graph in `tools/build-workflow.py`, regenerate both JSON files, run the tests, and re-test one real generation if node inputs changed.
- VideoFromSantai is the maintainers' own hosted service, and the README says so inline ("our own hosted service"). Keep that wording wherever it is linked. No tracking parameters on any link.
- Model and node licenses differ from the MIT code license: see `THIRD_PARTY_LICENSES.md`. The workflow is published for non-commercial use.
