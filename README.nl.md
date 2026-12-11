[English](README.md) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · **Nederlands**

# Gratis Kerstman-videogenerator — Persoonlijke video's met AI

Typ wat de Kerstman zegt en beschrijf zijn stem en uiterlijk. Je krijgt een Kerstman-video met lipsynchronisatie. Eén lokale ComfyUI-workflow: geen betaalde API, geen abonnement.

https://github.com/user-attachments/assets/d94c236c-6683-4737-8547-fba74129e9a5

> Ho ho ho! Vrolijk kerstfeest, Emma! Je bent dit jaar heel lief geweest, en ik ben erg trots op je.

## Hoe het werkt

Vul drie velden in `workflows/santa-generator.json` in en druk op Run: **wat de Kerstman zegt** (elke taal die VoxCPM2 ondersteunt), **zijn stem** (in eenvoudig Engels) en **zijn uiterlijk**. Modellen: FLUX.3 Klein (portret), VoxCPM2 (stem), LongCat-Video-Avatar 1.6 (video).

## Installatie

Je hebt [ComfyUI](https://github.com/comfyanonymous/ComfyUI), een NVIDIA-GPU en ongeveer 45 GB schijfruimte nodig. FLUX.3 Klein is een afgeschermd model: accepteer de licentie op Hugging Face en stel `HF_TOKEN` in.

```bash
python scripts/setup.py --comfyui /path/to/ComfyUI
```

## Licenties

Code: MIT. De modellen houden hun eigen licenties; het portretmodel (FLUX.3 Klein) is niet vrij voor commercieel gebruik. Details, gemeten tijden en wat niet is geverifieerd: [TESTING.md](TESTING.md), [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

## Geen GPU?

[VideoFromSantai](https://www.videofromsantai.com/), onze eigen onlinedienst, maakt persoonlijke Kerstman-video's vanaf €4,99. Hij gebruikt andere modellen dan dit project.

## Volledige documentatie in het Engels

[README.md](README.md) · [Projectpagina](https://4compu.github.io/free-santa-video-generator/nl/)
