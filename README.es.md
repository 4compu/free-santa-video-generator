[English](README.md) · [Français](README.fr.md) · **Español** · [Deutsch](README.de.md) · [Nederlands](README.nl.md)

# Generador gratuito de vídeos de Papá Noel — Vídeos personalizados con IA

Escribe lo que dice Papá Noel, describe su voz y su aspecto. Obtienes un vídeo de Papá Noel con sincronización labial. Un workflow local de ComfyUI: sin API de pago ni suscripción.

https://github.com/user-attachments/assets/bfab2986-b043-4921-88f2-9e8b078462c3

> ¡Jo, jo, jo! ¡Feliz Navidad, Emma! Has sido muy buena este año, y estoy muy orgulloso de ti.

## Cómo funciona

Rellena tres campos en `workflows/santa-generator.json` y pulsa Run: **lo que dice Papá Noel** (cualquier idioma que admita VoxCPM2), **su voz** (en inglés sencillo) y **su aspecto**. Modelos: FLUX.3 Klein (retrato), VoxCPM2 (voz), LongCat-Video-Avatar 1.6 (vídeo).

## Instalación

Necesitas [ComfyUI](https://github.com/comfyanonymous/ComfyUI), una GPU NVIDIA y unos 45 GB de disco. FLUX.3 Klein es un modelo de acceso restringido: acepta su licencia en Hugging Face y define `HF_TOKEN`.

```bash
python scripts/setup.py --comfyui /path/to/ComfyUI
```

## Licencias

Código: MIT. Los modelos mantienen sus propias licencias; el modelo de retrato (FLUX.3 Klein) no es libre para uso comercial. Detalles, tiempos medidos y lo que no está verificado: [TESTING.md](TESTING.md), [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

## ¿Sin GPU?

[VideoFromSantai](https://www.videofromsantai.com/), nuestro propio servicio en línea, crea vídeos personalizados de Papá Noel desde 4,99 €. Usa otros modelos distintos a los de este proyecto.

## Documentación completa en inglés

[README.md](README.md) · [Página del proyecto](https://4compu.github.io/free-santa-video-generator/es/)
