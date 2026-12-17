"""Transcreve o áudio de um vídeo com o Whisper (faster-whisper) e salva
as legendas palavra por palavra no formato que o Remotion usa.

Uso:
    python3 scripts/transcrever.py                  # usa public/video.mp4
    python3 scripts/transcrever.py public/outro.mp4 --modelo medium

Modelos: tiny, base, small (padrão), medium, large-v3.
Os maiores acertam mais, mas demoram mais.
"""
import argparse
import json
from pathlib import Path

from faster_whisper import WhisperModel

PASTA = Path(__file__).resolve().parent.parent

parser = argparse.ArgumentParser()
parser.add_argument("video", nargs="?", default=str(PASTA / "public" / "video.mp4"))
parser.add_argument("--saida", default=str(PASTA / "public" / "legendas.json"))
parser.add_argument("--modelo", default="small")
parser.add_argument("--idioma", default="pt")
args = parser.parse_args()

print(f"Carregando o modelo '{args.modelo}' (na primeira vez ele é baixado)...")
modelo = WhisperModel(args.modelo, device="cpu", compute_type="int8")

print(f"Transcrevendo {args.video}...")
segmentos, info = modelo.transcribe(
    args.video,
    language=args.idioma,
    word_timestamps=True,
    vad_filter=True,
)

legendas = []
for seg in segmentos:
    for p in seg.words or []:
        texto = p.word if p.word.startswith(" ") else " " + p.word
        legendas.append({
            "text": texto,
            "startMs": round(p.start * 1000),
            "endMs": round(p.end * 1000),
            "timestampMs": round((p.start + p.end) / 2 * 1000),
            "confidence": round(p.probability, 3),
        })
    print(f"  [{seg.start:6.1f}s] {seg.text.strip()}")

Path(args.saida).write_text(json.dumps(legendas, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"\nPronto: {len(legendas)} palavras salvas em {args.saida}")
