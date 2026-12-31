#!/usr/bin/env python3
import argparse
import json
import re
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path

COMMON_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "C:/Windows/Fonts/arial.ttf",
]


def load_script(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("title", "text", "duration"):
        if key not in data:
            raise ValueError(f"Champ manquant : {key}")
    if not isinstance(data["title"], str) or not data["title"].strip():
        raise ValueError("Le titre doit être une chaîne non vide")
    if not isinstance(data["text"], str) or not data["text"].strip():
        raise ValueError("Le texte doit être une chaîne non vide")
    duration = data["duration"]
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or duration <= 0:
        raise ValueError("La durée doit être un nombre positif")
    return data


def split_sentences(text):
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]


def build_subtitle_entries(text, duration):
    sentences = split_sentences(text)
    if not sentences:
        raise ValueError("Aucun sous-titre à générer")
    if duration < len(sentences):
        raise ValueError("La durée est trop courte pour les sous-titres")
    weights = [max(len(sentence.split()), 1) for sentence in sentences]
    total_weight = sum(weights)
    entries = []
    start = 0.0
    cumulative_weight = 0
    for index, (sentence, weight) in enumerate(zip(sentences, weights)):
        cumulative_weight += weight
        end = duration if index == len(sentences) - 1 else duration * cumulative_weight / total_weight
        entries.append((start, end, sentence))
        start = end
    return entries


def chunk_entries(entries, max_chars):
    chunked = []
    for start, end, text in entries:
        chunks = textwrap.wrap(text, width=max_chars, break_long_words=False, break_on_hyphens=False) or [text]
        total_words = sum(max(len(chunk.split()), 1) for chunk in chunks)
        cumulative_words = 0
        chunk_start = start
        for index, chunk in enumerate(chunks):
            cumulative_words += max(len(chunk.split()), 1)
            chunk_end = end if index == len(chunks) - 1 else start + (end - start) * cumulative_words / total_words
            chunked.append((chunk_start, chunk_end, chunk))
            chunk_start = chunk_end
    return chunked


def find_font(explicit=None):
    candidates = [Path(explicit)] if explicit else [Path(path) for path in COMMON_FONTS]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError("Police introuvable. Indiquez un fichier TTF avec --font.")


def probe_duration(path):
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())


def generate_voice(text, model, output):
    subprocess.run(
        ["piper", "--model", str(model), "--output_file", str(output)],
        input=text,
        text=True,
        check=True,
    )


def transcribe_whisper(audio, model_size):
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(audio), beam_size=5)
    entries = []
    for segment in segments:
        text = segment.text.strip()
        if text:
            entries.append((float(segment.start), float(segment.end), text))
    if not entries:
        raise RuntimeError("Whisper n’a produit aucun sous-titre")
    return entries


def render(script_path, output, font=None, piper_model=None, audio=None, whisper_model=None):
    script = load_script(script_path)
    if piper_model and audio:
        raise ValueError("Utilisez soit --piper-model, soit --audio, pas les deux")
    if whisper_model and not (piper_model or audio):
        raise ValueError("Whisper nécessite une voix générée avec Piper ou un fichier --audio")
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        font_path = find_font(font)
        shutil.copyfile(font_path, work / "font.ttf")
        (work / "title.txt").write_text(script["title"], encoding="utf-8")
        audio_path = None
        if piper_model:
            audio_path = work / "voice.wav"
            generate_voice(script["text"], piper_model.resolve(), audio_path)
        elif audio:
            audio_path = audio.resolve()
        duration = float(script["duration"])
        if audio_path:
            duration = max(duration, probe_duration(audio_path) + 1.0)
        width = int(script.get("width", 1080))
        height = int(script.get("height", 1920))
        fps = int(script.get("fps", 30))
        background = script.get("background", "0x102A43")
        if whisper_model:
            entries = transcribe_whisper(audio_path, whisper_model)
        else:
            entries = build_subtitle_entries(script["text"], duration)
        entries = chunk_entries(entries, max(20, width // 26))
        for index, (_, _, text) in enumerate(entries):
            (work / f"subtitle_{index}.txt").write_text(text, encoding="utf-8")
        color = f"color=c={background}:s={width}x{height}:r={fps}:d={duration}"
        command = ["ffmpeg", "-y", "-f", "lavfi", "-i", color]
        if audio_path:
            command += ["-i", str(audio_path)]
        filters = [
            "drawtext=fontfile=font.ttf:textfile=title.txt:"
            "x=(w-text_w)/2:y=120:fontsize=64:fontcolor=white:"
            "box=1:boxcolor=black@0.5:boxborderw=20"
        ]
        for index, (start, end, _) in enumerate(entries):
            filters.append(
                f"drawtext=fontfile=font.ttf:textfile=subtitle_{index}.txt:"
                f"x=(w-text_w)/2:y=h-300:fontsize=48:fontcolor=white:"
                f"box=1:boxcolor=black@0.5:boxborderw=20:"
                f"enable='between(t,{start:.3f},{end:.3f})'"
            )
        command += ["-vf", ",".join(filters)]
        if audio_path:
            command += ["-map", "0:v", "-map", "1:a", "-af", "apad", "-c:a", "aac"]
        command += ["-t", str(duration), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(output)]
        subprocess.run(command, cwd=work, check=True)
    return output


def main():
    parser = argparse.ArgumentParser(description="Génère une vidéo verticale à partir d’un script JSON.")
    parser.add_argument("script", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--font")
    parser.add_argument("--piper-model", type=Path)
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--whisper-model")
    args = parser.parse_args()
    try:
        output = render(
            args.script,
            args.output,
            font=args.font,
            piper_model=args.piper_model,
            audio=args.audio,
            whisper_model=args.whisper_model,
        )
    except (ValueError, FileNotFoundError, RuntimeError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Erreur : {exc}\n")
    print(output)


if __name__ == "__main__":
    main()
