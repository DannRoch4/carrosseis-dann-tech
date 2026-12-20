"""Baixa os contatos do site (Blob privado da Vercel) pra uma planilha CSV fora do repo (repo é público).

Uso: python leads.py                 -> E:\\Ferramentas\\danntech-leads\\leads.csv (ou %LOCALAPPDATA% sem disco E)
Precisa do site/.env.local com BLOB_READ_WRITE_TOKEN (vercel env pull dentro de site/). Nunca versionar o CSV.
"""
import csv
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOKEN = next(l.split("=", 1)[1].strip().strip('"') for l in (ROOT / "site/.env.local").read_text().splitlines() if l.startswith("BLOB_READ_WRITE_TOKEN="))
DESTINO = (Path("E:/Ferramentas") if Path("E:/").exists() else Path(os.environ["LOCALAPPDATA"])) / "danntech-leads" / "leads.csv"


def pedir(url: str):
    r = urllib.request.Request(url, headers={"authorization": f"Bearer {TOKEN}", "x-api-version": "11"})
    with urllib.request.urlopen(r, timeout=30) as resp:
        return resp.read()


leads, cursor = [], None
while True:
    q = {"prefix": "leads/", "limit": "1000"} | ({"cursor": cursor} if cursor else {})
    pag = json.loads(pedir("https://vercel.com/api/blob/?" + urllib.parse.urlencode(q)))
    for b in pag.get("blobs", []):
        leads.append(json.loads(pedir(b["url"])))
    cursor = pag.get("cursor")
    if not pag.get("hasMore"):
        break
DESTINO.parent.mkdir(parents=True, exist_ok=True)
with DESTINO.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, extrasaction="ignore", restval="", fieldnames=["data", "nome", "email", "telefone", "palavra", "origem", "consentimento"], delimiter=";")
    w.writeheader()
    w.writerows(sorted(leads, key=lambda x: x["data"]))
print(f"{len(leads)} contatos em {DESTINO}")
