"""Valida a fila sem renderizar: regras do CLAUDE.md (slides, bônus, promessa, palavra-chave,
botões, imagens, legenda) + simula 14 dias de horários do postar.yml. Uso: python validar.py"""
import json, re, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from collections import Counter

f = json.load(open("fila.json", encoding="utf-8"))
erros, avisos = [], []
pend = [p for p in f if p["status"] == "pendente"]
for k, n in Counter(p["id"] for p in f).items():
    if n > 1: erros.append(f"id repetido {k}")
for k, n in Counter(p.get("palavra_chave") for p in f).items():
    if n > 1: erros.append(f"palavra_chave repetida {k}")
num = lambda s: re.match(r"^\s*(\d+)\s*/", s.get("titulo", ""))
for p in pend:
    i = p["id"]; s = p.get("slides", []); ex = p.get("pdf_extra", [])
    if not 1 <= len(s) <= 9: erros.append(f"{i}: {len(s)} slides")
    kw = p.get("palavra_chave", "")
    if kw != unicodedata.normalize("NFKD", kw).encode("ascii", "ignore").decode().upper() or " " in kw:
        erros.append(f"{i}: palavra_chave inválida {kw!r}")
    if kw and not p.get("link_dm") and len(ex) < 3: erros.append(f"{i}: sem pdf_extra (>=3)")
    if p.get("promessa"):
        itens = sum(1 for x in s + ex if num(x))
        if itens < int(p["promessa"]): erros.append(f"{i}: promete {p['promessa']}, tem {itens}")
    ns = [int(num(x).group(1)) for x in s + ex if num(x)]
    if ns and ns != list(range(1, len(ns) + 1)): avisos.append(f"{i}: numeração fora de ordem {ns}")
    ld = p.get("link_dm")
    if ld:
        for b in (ld.get("botoes") or [ld]):
            if len(b.get("botao", "")) > 20: erros.append(f"{i}: botão >20 {b.get('botao')!r}")
            if not str(b.get("url", "")).startswith("http"): erros.append(f"{i}: url inválida")
    for x in s:
        if x.get("imagem") and not Path(x["imagem"]).exists(): erros.append(f"{i}: imagem não existe {x['imagem']}")
    leg = p.get("legenda", "")
    if len(leg.split("\n")[0]) > 125: avisos.append(f"{i}: 1ª linha da legenda {len(leg.split(chr(10))[0])} chars")
    tags = re.findall(r"#\w+", leg)
    if not 3 <= len(tags) <= 5: avisos.append(f"{i}: {len(tags)} hashtags")
    if len(leg) > 2200: erros.append(f"{i}: legenda >2200")
    if p.get("rodape") is None: avisos.append(f"{i}: sem rodape")
    if p.get("media_id") or p.get("postado_em"): erros.append(f"{i}: pendente com media_id/postado_em")

# simula os horários com a mesma função do workflow: cron de 15 em 15 min, GitHub pula 80%
import random
from horario import BRT, decidir
random.seed(1)
DIAS = {1, 3}  # mesmo --dias do postar.yml
ult = max((datetime.fromisoformat(p["postado_em"]) for p in f if p.get("postado_em")), default=datetime.now(BRT))
postados, falhas = [ult.astimezone(BRT)], []
inicio = postados[0].replace(minute=7, second=0, microsecond=0)
for i in range(14 * 96):
    agora = inicio + timedelta(minutes=15 * i)
    if random.random() < 0.8 or agora <= postados[-1]: continue
    alvo = decidir(agora, postados, (15,), DIAS)  # carrossel: ter/qui às 15h (desde 08/12/2026)
    if alvo: postados.append(max(alvo, agora) + timedelta(minutes=3))
dia = inicio.replace(hour=0, minute=0)
for d in range(1, 13):
    for h, ate in ((15, 23),):
        alvo = dia.replace(hour=h) + timedelta(days=d)
        if alvo.weekday() not in DIAS: continue
        n = sum(1 for t in postados if alvo - timedelta(minutes=30) <= t < alvo + timedelta(hours=ate))
        if n != 1: falhas.append(f"{alvo:%d/%m %Hh}: {n} posts")
# Reels (reels.json): entrega aponta pra post do fila.json com a mesma palavra-chave
rp = Path("reels.json")
reels = json.loads(rp.read_text(encoding="utf-8")) if rp.exists() else []
por_id = {p["id"]: p for p in f}
for k, n in Counter(r["id"] for r in reels).items():
    if n > 1: erros.append(f"reels: id repetido {k}")
# palavra-chave de Reels com conteúdo próprio não pode repetir a de nenhum post (Reels e carrossel nunca iguais)
chaves_fila = {p.get("palavra_chave") for p in f if p.get("palavra_chave")}
chaves_reels = Counter(r.get("palavra_chave") for r in reels if r.get("fonte") == "roteiro" and r["status"] != "descartado")
for r in reels:
    if r.get("fonte") != "roteiro" or r["status"] != "pendente": continue
    k = r.get("palavra_chave")
    if not k: erros.append(f"{r['id']}: sem palavra_chave")
    elif k in chaves_fila or chaves_reels[k] > 1: erros.append(f"{r['id']}: palavra_chave {k} já usada (Reels tem que ser assunto novo)")
    if not (r.get("link_dm") or r.get("pdf_url")): erros.append(f"{r['id']}: Reels próprio sem link_dm/pdf_url pra entregar na DM")
    for b in (r.get("link_dm") or {}).get("botoes") or [r.get("link_dm") or {}]:
        if len(b.get("botao", "")) > 20: erros.append(f"{r['id']}: botão >20 caracteres")
for r in reels:
    if r["status"] != "pendente": continue
    alvo = por_id.get(r.get("entrega", "")) if r.get("fonte") != "roteiro" else r
    if not alvo: erros.append(f"{r['id']}: entrega {r.get('entrega')!r} não existe no fila.json"); continue
    if r.get("palavra_chave") != alvo.get("palavra_chave"):
        erros.append(f"{r['id']}: palavra_chave {r.get('palavra_chave')} ≠ {alvo.get('palavra_chave')} do post {alvo['id']}")
    # "cta": "pergunta" | "salvar" = teste de CTA sem "Comenta X" (decisão de 08/12/2026); o bot segue entregando a palavra-chave
    if r.get("cta") not in (None, "pergunta", "salvar"): erros.append(f"{r['id']}: cta inválido {r.get('cta')!r}")
    if not r.get("cta") and f'"{r.get("palavra_chave")}"' not in r.get("legenda", ""): erros.append(f"{r['id']}: legenda sem a palavra-chave")
    if len(r.get("legenda", "")) > 2200: erros.append(f"{r['id']}: legenda >2200")
    if len(r.get("legenda", "").split("\n")[0]) > 125: avisos.append(f"{r['id']}: 1ª linha da legenda >125")
rasc = sum(1 for r in reels if r["status"] == "rascunho")
if rasc: avisos.append(f"reels: {rasc} Short(s) novo(s) em rascunho esperando texto")
print(f"reels pendentes: {sum(1 for r in reels if r['status'] == 'pendente')}")

print(f"pendentes: {len(pend)} | erros: {len(erros)} | avisos: {len(avisos)}")
for e in erros: print("ERRO", e)
for a in avisos: print("aviso", a)
print("simulação 14 dias com atraso 0-40 min:", "ok, 1 post por horário" if not falhas else falhas)
raise SystemExit(1 if erros or falhas else 0)
