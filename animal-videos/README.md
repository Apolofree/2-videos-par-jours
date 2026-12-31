# Vidéos animaux insolites

Premier test de production locale d’une vidéo verticale de 20 à 30 secondes.

## Prérequis

- Python 3.10 ou plus récent
- FFmpeg et ffprobe
- Une police TTF, par exemple DejaVu Sans
- Facultatif : Piper pour la voix off et faster-whisper pour la transcription

Les sous-titres sont rendus avec `drawtext` ; libass n’est pas nécessaire.

## Générer la vidéo test sans voix

```bash
cd animal-videos
python3 generate_video.py scripts/octopus.json \
  --output output/octopus.mp4 \
  --font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
```

## Générer avec une voix Piper

Téléchargez d’abord un modèle Piper compatible, puis :

```bash
python3 generate_video.py scripts/octopus.json \
  --output output/octopus.mp4 \
  --piper-model /chemin/vers/modele.onnx \
  --font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
```

## Utiliser une voix existante et Whisper

Installez `faster-whisper`, puis :

```bash
python3 generate_video.py scripts/octopus.json \
  --output output/octopus.mp4 \
  --audio /chemin/vers/voix.wav \
  --whisper-model tiny \
  --font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
```

## Tests

```bash
cd animal-videos
python3 -m unittest discover -s tests -v
```

## Validation avant publication

- Vérifier les faits et citer les sources.
- Vérifier les licences des images, vidéos, voix et musiques.
- Regarder le MP4 en entier et contrôler la voix et les sous-titres.
- Programmer la publication avec les outils natifs de TikTok ou YouTube.

Cron peut lancer la génération locale à une heure fixe. Il ne publie pas les vidéos et ne fonctionne que si la machine est allumée.
