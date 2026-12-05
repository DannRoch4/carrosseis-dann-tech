"""Decide se o workflow deve postar agora. Usado por postar.yml, reels.yml e validar.py.

Uso: python horario.py <arquivo.json> <hora> [<hora> ...] [--dias 0,2,4]   (horas de Brasília; dias 0=seg)
Escreve go= e alvo= no GITHUB_OUTPUT. EVENTO=workflow_dispatch posta na hora.
Horário perdido não se perde: vale o último horário sem post, até o próximo assumir.
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

BRT = timezone(timedelta(hours=-3))
ANTECEDENCIA = timedelta(minutes=60)  # o run pode chegar antes e esperar a hora exata
FOLGA = timedelta(minutes=30)  # post feito até 30 min antes conta como o do horário


def decidir(agora, postados, horas, dias=None):
    """Horário que deve ser postado agora, ou None se ele já foi postado.
    dias: dias da semana com post (0=seg ... 6=dom); None = todo dia."""
    hoje = agora.replace(hour=0, minute=0, second=0, microsecond=0)
    slots = [hoje.replace(hour=h) + timedelta(days=d) for d in range(-7, 1) for h in horas]
    slots = [s for s in slots if dias is None or s.weekday() in dias]
    alvo = max(s for s in slots if s - ANTECEDENCIA <= agora)
    return None if any(t >= alvo - FOLGA for t in postados) else alvo


def main():
    args, dias = sys.argv[1:], None
    if "--dias" in args:
        i = args.index("--dias")
        dias = {int(d) for d in args[i + 1].split(",")}
        del args[i:i + 2]
    arquivo, horas = args[0], [int(h) for h in args[1:]]
    go, alvo = True, None
    if os.environ.get("EVENTO") == "schedule":
        with open(arquivo, encoding="utf-8") as f:
            itens = json.load(f)
        postados = [datetime.fromisoformat(p["postado_em"]) for p in itens if p.get("postado_em")]
        agora = datetime.now(BRT)
        alvo = decidir(agora, postados, horas, dias)
        go = alvo is not None
        print("agora", agora.strftime("%d/%m %H:%M"), "|",
              f"horário {alvo:%d/%m %H:%M}" if go else "horário atual já postado")
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"go={'true' if go else 'false'}\n")
        if alvo:
            f.write(f"alvo={int(alvo.timestamp())}\n")


if __name__ == "__main__":
    main()
