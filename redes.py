"""Textos prontos pra colar no TikTok e no YouTube Shorts, ao lado do vídeo em ~/Videos/Reels Dann Tech.

Uso: python redes.py   (também roda sozinho no fim do `reels_roteiro.py <id> --site` e do `site.py`)

Pra cada Reels de roteiro pendente ou postado com vídeo "(TikTok e Shorts).mp4" na pasta:
  <id> - PALAVRA (TikTok).txt   -> link danntechbr.vercel.app/<palavra>?o=tiktok
  <id> - PALAVRA (YouTube).txt  -> link ...?o=youtube + #shorts
O link leva pra página com o formulário (e-mail) que entrega o PDF. A versão do Instagram não fica na pasta
(ela posta sozinha); sobra dela é apagada quando a versão TikTok/Shorts existe.
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PASTA = Path.home() / "Videos" / "Reels Dann Tech"
SITE = "danntechbr.vercel.app"


def slug(kw: str) -> str:
    return unicodedata.normalize("NFKD", kw).encode("ascii", "ignore").decode().lower()


def legenda(item: dict, origem: str) -> str:
    blocos = [b.strip() for b in item.get("legenda", "").split("\n\n") if b.strip()]
    if not blocos:
        return ""
    tags = blocos[-1] if blocos[-1].startswith("#") else ""
    corpo = [b for b in blocos[1:] if not b.startswith(("Comenta", "Mais dicas", "#", "Salva pra")) and "dtboost" not in b]
    link = f"https://{SITE}/{slug(item['palavra_chave'])}?o={origem}"
    partes = [blocos[0], f"📥 Guia completo + PDF grátis: {link}", *corpo,
              "Segue o perfil: dica nova de Windows, PC e IA todo dia."]
    if tags:
        partes.append(tags + (" #shorts" if origem == "youtube" else ""))
    return "\n\n".join(partes) + "\n"


def atualizar() -> int:
    if not PASTA.is_dir():
        return 0
    reels = json.loads((ROOT / "reels.json").read_text(encoding="utf-8"))
    n = 0
    for r in reels:
        if r.get("fonte") != "roteiro" or r.get("status") not in ("pendente", "postado"):
            continue
        base = f"{r['id']} - {r['palavra_chave']}"
        if not (PASTA / f"{base} (TikTok e Shorts).mp4").is_file():
            continue
        for rede, origem in (("TikTok", "tiktok"), ("YouTube", "youtube")):
            (PASTA / f"{base} ({rede}).txt").write_text(legenda(r, origem), encoding="utf-8")
        for velho in (f"{base}.mp4", f"{base}.txt", f"{base} (TikTok e Shorts).txt"):
            (PASTA / velho).unlink(missing_ok=True)
        n += 1
    return n


if __name__ == "__main__":
    print(f"{atualizar()} vídeos com texto pronto em {PASTA}")
