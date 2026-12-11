[English](README.md) · [Français](README.fr.md) · [Español](README.es.md) · **Deutsch** · [Nederlands](README.nl.md)

# Kostenloser Weihnachtsmann-Videogenerator — Personalisierte Videos mit KI

Schreibe, was der Weihnachtsmann sagt, und beschreibe seine Stimme und sein Aussehen. Du erhältst ein lippensynchrones Weihnachtsmann-Video. Ein lokaler ComfyUI-Workflow: keine kostenpflichtige API, kein Abo.

https://github.com/user-attachments/assets/1f7f93ee-4e64-4a57-af28-d873cec430dd

> Ho ho ho! Frohe Weihnachten, Emma! Du warst dieses Jahr sehr brav, und ich bin so stolz auf dich.

## So funktioniert es

Fülle in `workflows/santa-generator.json` drei Felder aus und drücke Run: **was der Weihnachtsmann sagt** (jede von VoxCPM2 unterstützte Sprache), **seine Stimme** (in einfachem Englisch) und **sein Aussehen**. Modelle: FLUX.3 Klein (Porträt), VoxCPM2 (Stimme), LongCat-Video-Avatar 1.6 (Video).

## Installation

Du brauchst [ComfyUI](https://github.com/comfyanonymous/ComfyUI), eine NVIDIA-GPU und etwa 45 GB Speicherplatz. FLUX.3 Klein ist ein zugangsbeschränktes Modell: Akzeptiere die Lizenz auf Hugging Face und setze `HF_TOKEN`.

```bash
python scripts/setup.py --comfyui /path/to/ComfyUI
```

## Lizenzen

Code: MIT. Die Modelle behalten ihre eigenen Lizenzen; das Porträtmodell (FLUX.3 Klein) ist für kommerzielle Nutzung nicht frei. Details, gemessene Zeiten und was nicht überprüft ist: [TESTING.md](TESTING.md), [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

## Keine GPU?

[VideoFromSantai](https://www.videofromsantai.com/), unser eigener Online-Dienst, erstellt personalisierte Weihnachtsmann-Videos ab 4,99 €. Er nutzt andere Modelle als dieses Projekt.

## Vollständige Dokumentation auf Englisch

[README.md](README.md) · [Projektseite](https://4compu.github.io/free-santa-video-generator/de/)
