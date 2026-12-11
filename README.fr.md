[English](README.md) · **Français** · [Español](README.es.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md)

# Générateur de vidéo du Père Noël gratuit — Vidéos personnalisées avec l'IA

Écrivez ce que dit le Père Noël, décrivez sa voix et son look. Vous obtenez une vidéo du Père Noël avec synchronisation labiale. Un workflow ComfyUI local : pas d'API payante, pas d'abonnement.

https://github.com/user-attachments/assets/c3e5812f-993b-494f-bfb6-4e9b9bf233af

> Ho ho ho ! Joyeux Noël, Emma ! Tu as été très gentille cette année, et je suis très fier de toi.

## Comment ça marche

Remplissez trois champs dans `workflows/santa-generator.json` et lancez : **ce que dit le Père Noël** (toute langue prise en charge par VoxCPM2), **sa voix** (en anglais simple) et **son apparence**. Modèles : FLUX.3 Klein (portrait), VoxCPM2 (voix), LongCat-Video-Avatar 1.6 (vidéo).

## Installation

Il faut [ComfyUI](https://github.com/comfyanonymous/ComfyUI), un GPU NVIDIA et environ 45 Go d'espace disque. FLUX.3 Klein est un modèle à accès restreint : acceptez sa licence sur Hugging Face et définissez `HF_TOKEN`.

```bash
python scripts/setup.py --comfyui /path/to/ComfyUI
```

## Licences

Code : MIT. Les modèles gardent leurs propres licences ; le modèle de portrait (FLUX.3 Klein) n'est pas libre pour un usage commercial. Détails, temps mesurés et ce qui n'est pas vérifié : [TESTING.md](TESTING.md), [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

## Pas de GPU ?

[VideoFromSantai](https://www.videofromsantai.com/), notre propre service en ligne, crée des vidéos personnalisées du Père Noël à partir de 4,99 €. Il utilise d'autres modèles que ce projet.

## Documentation complète en anglais

[README.md](README.md) · [Page du projet](https://4compu.github.io/free-santa-video-generator/fr/)
