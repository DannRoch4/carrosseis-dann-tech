"""Relatório de desempenho do Instagram -> relatorios/AAAA-MM-DD.md (curto, pra ler com poucos tokens).

Uso: IG_ACCESS_TOKEN=... IG_USER_ID=... python insights.py
"""
import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
API = f"https://graph.facebook.com/{os.environ.get('GRAPH_VERSION', 'v23.0')}"
TOKEN = os.environ["IG_ACCESS_TOKEN"].strip()
IG = os.environ["IG_USER_ID"].strip()
METRICAS = ["reach", "views", "likes", "comments", "saved", "shares", "follows", "profile_visits", "total_interactions"]


def get(caminho: str, **params) -> dict:
    params["access_token"] = TOKEN
    r = requests.get(f"{API}/{caminho}", params=params, timeout=30)
    return r.json() if r.ok else {}


def metricas_post(media_id: str) -> dict:
    out = {}
    for m in METRICAS:  # uma por vez: métrica não suportada não derruba as outras
        d = get(f"{media_id}/insights", metric=m).get("data", [])
        if d:
            out[m] = d[0]["values"][0]["value"]
    return out


def seguidores_dia(dias: int = 28) -> list:
    """Seguidores ganhos por dia (follower_count, period=day; a API só guarda 30 dias). [(AAAA-MM-DD, n)]"""
    ate = datetime.now(timezone.utc)
    d = get(f"{IG}/insights", metric="follower_count", period="day",
            since=int((ate - timedelta(days=dias)).timestamp()), until=int(ate.timestamp())).get("data", [])
    return [(v["end_time"][:10], v["value"]) for v in (d[0]["values"] if d else [])]


def main():
    conta = get(IG, fields="username,followers_count,media_count")
    fila = {p.get("media_id"): p for p in json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))}
    # Reels (reels.json) aparecem com o id deles (N001, R01...) na coluna "fila"
    fila.update({r.get("media_id"): r for r in json.loads((ROOT / "reels.json").read_text(encoding="utf-8"))
                 if r.get("media_id")})
    posts = get(f"{IG}/media", fields="id,caption,media_type,timestamp,permalink", limit=30).get("data", [])
    linhas = []
    for p in posts:
        m = metricas_post(p["id"])
        f = fila.get(p["id"], {})
        tema = f.get("layout") or ("reels" if p.get("media_type") == "VIDEO" else "")
        titulo = (p.get("caption") or "").split("\n")[0][:60]
        score = m.get("shares", 0) * 3 + m.get("saved", 0) * 2 + m.get("comments", 0) + m.get("follows", 0) * 5
        linhas.append((score, p["timestamp"][:16], f.get("id", "-"), tema, titulo, m))
    linhas.sort(reverse=True)

    hoje = date.today().isoformat()
    seg = conta.get("followers_count") or 0
    meta = next((m for m in (5000, 10000, 15000, 20000, 30000, 50000, 75000, 100000) if seg < m), 100000)
    out = [f"# Relatório {hoje} @{conta.get('username')}",
           f"Seguidores: **{seg}** | Posts: {conta.get('media_count')} | Próxima meta: {meta} (faltam {max(meta - seg, 0)})", "",
           "Score = compart×3 + salv×2 + coment + seguidores×5. Maior primeiro.", "",
           "| score | data UTC | fila | modelo | alcance | views | curt | coment | salv | compart | seguiu | 1ª linha |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s, ts, fid, tema, tit, m in linhas:
        out.append(f"| {s} | {ts} | {fid} | {tema} | {m.get('reach', '')} | {m.get('views', '')} | {m.get('likes', '')} | "
                   f"{m.get('comments', '')} | {m.get('saved', '')} | {m.get('shares', '')} | {m.get('follows', '')} | {tit} |")
    dia = seguidores_dia()
    out += ["", "## Seguidores novos por dia (API follower_count)", ""]
    if dia:
        out += ["Total no período: " + str(sum(n for _, n in dia)), "", "| dia | novos |", "|---|---|"]
        out += [f"| {d} | {n} |" for d, n in dia]
    else:
        out.append("Sem dados (a API só entrega com 100+ seguidores e permissão instagram_manage_insights).")
    pasta = ROOT / "relatorios"
    pasta.mkdir(exist_ok=True)
    (pasta / f"{hoje}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:8 + min(5, len(linhas))]))


if __name__ == "__main__":
    main()
