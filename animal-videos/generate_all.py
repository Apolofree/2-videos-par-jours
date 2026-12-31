#!/usr/bin/env python3
import argparse
from pathlib import Path

from generate_video import render


def main():
    parser = argparse.ArgumentParser(description="Génère toutes les vidéos d’un dossier de scripts JSON.")
    parser.add_argument("--scripts-dir", type=Path, default=Path(__file__).resolve().parent / "scripts")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "output")
    parser.add_argument("--font", required=True)
    parser.add_argument("--piper-model", type=Path)
    parser.add_argument("--whisper-model")
    args = parser.parse_args()
    scripts = sorted(args.scripts_dir.glob("*.json"))
    if not scripts:
        parser.error(f"Aucun script JSON dans {args.scripts_dir}")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for script in scripts:
        output = args.output_dir / f"{script.stem}.mp4"
        render(script, output, font=args.font, piper_model=args.piper_model, whisper_model=args.whisper_model)
        print(output)


if __name__ == "__main__":
    main()
