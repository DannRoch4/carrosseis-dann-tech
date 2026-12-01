"""Normaliza texto pt-BR pra TTS: números, datas, anos, unidades, versões e siglas viram escrita falada.

Só o áudio usa isso; legenda e slides continuam com a grafia original.
Uso: from fala_ptbr import normalizar  |  python fala_ptbr.py "GTA 6 saiu em 19/11/2026"
"""
import re
import sys

UNI = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze",
       "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
DEZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
CEM = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos",
       "oitocentos", "novecentos"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
         "novembro", "dezembro"]
# substantivos femininos comuns no nicho: "2 telas" -> "duas telas"
FEM = r"(horas?|vezes|semanas?|telas?|abas?|dicas?|pastas?|placas?|versões|portas?|câmeras?|baterias?|janelas?|teclas?|opções|formas?|maneiras?|funções|gerações|camadas?|horas)"
# siglas lidas letra a letra em pt-BR (deixar fora as que o modelo já fala bem, ex.: PC, USB)
SIGLAS = {"GTA": "gê tê á", "KB": "cá bê", "SSD": "ésse ésse dê", "HD": "agá dê", "RTX": "érre tê xis",
          "GTX": "gê tê xis", "CPU": "cê pê u", "GPU": "gê pê u", "RAM": "rám", "FPS": "éfe pê ésse",
          "BIOS": "bíus", "DNS": "dê ene ésse", "VPN": "vê pê ene", "IA": "i á", "PS5": "PS cinco",
          "PS4": "PS quatro", "Xbox": "équis box", "4K": "quatro cá", "8K": "oito cá", "5G": "cinco gê",
          "4G": "quatro gê", "Wi-Fi": "uái fái", "WiFi": "uái fái", "NVMe": "ene vê eme é", "HDMI": "agá dê eme i",
          "NVIDIA": "Êne vídia", "Nvidia": "Êne vídia", "XMP": "xis eme pê", "AMD": "a eme dê", "PDF": "pê dê éfe",
          "n8n": "ene oito ene", "VRAM": "vê rám", "GOG": "gê ó gê"}
# palavras em inglês do jeito que se fala no Brasil (sem diferenciar maiúscula); a legenda mantém a grafia original
TERMOS = {"bios": "bíus", "expo": "ékspo", "scrcpy": "iscrím... cópi", "github": "guíti rábi", "localsend": "lôucau sénd",
          "upscayl": "âpskêiu", "ollama": "olâma", "open webui": "ôupen uéb iú ái", "sunshine": "sânxaine",
          "moonlight": "múnlaiti", "quicklook": "cuíqui lúqui", "playnite": "plêi náiti", "rustdesk": "rãst désqui",
          "teamviewer": "tím viúer", "anydesk": "éni désqui", "immich": "ímiqui", "buzz": "bâz", "whisper": "uísper",
          "claude": "clód", "claude code": "clód côud", "skill": "squíl", "skills": "squíls", "plugin": "plâguin",
          "plugins": "plâguins", "stutter": "stâter", "dual channel": "duál tchénel", "channel": "tchénel",
          "deepseek": "dípsik", "gemma": "jéma", "qwen": "cuén", "gpt-oss": "gê pê tê ó ésse ésse",
          "chatgpt": "tchát gê pê tê", "steam": "stím", "epic": "épiqui", "airdrop": "ér drópi", "google": "gúgou",
          "whatsapp": "uótsápi", "low": "lôu", "shader": "xêider", "driver": "dráiver", "benchmark": "bêntchmarqui",
          "overclock": "ôverclóqui", "marketplace": "márquetiplêis", "backup": "béquiâpi", "iphone": "ái fôni",
          "mac": "méqui", "linux": "línucs", "elevenlabs": "ilévenlébs", "voicestudio": "vóici stúdio",
          "slots": "slóts", "download": "daunlôudi", "gamer": "guêimer", "launcher": "lóntcher", "launchers": "lóntchers",
          "dt boost": "dê tê bûst", "boost": "bûst", "pro": "pró"}
UNIDADES = {"GB": "gigas", "TB": "terabytes", "MB": "megas", "KB": "kilobytes", "GHz": "gigahertz",
            "MHz": "megahertz", "Hz": "hertz", "mAh": "miliamperes", "W": "watts", "ms": "milissegundos",
            "Mbps": "megas", "Gbps": "gigas", "fps": "FPS", "pol": "polegadas", "%": "por cento"}


def extenso(n: int, fem: bool = False) -> str:
    if n < 0:
        return "menos " + extenso(-n, fem)
    if n < 20:
        s = UNI[n]
        if fem and n in (1, 2):
            s = "uma" if n == 1 else "duas"
        return s
    if n < 100:
        d, u = divmod(n, 10)
        return DEZ[d] + ("" if u == 0 else " e " + extenso(u, fem))
    if n == 100:
        return "cem"
    if n < 1000:
        c, r = divmod(n, 100)
        cs = CEM[c]
        if fem and c > 1:
            cs = cs[:-2] + "as"
        return cs + ("" if r == 0 else " e " + extenso(r, fem))
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        ms = "mil" if m == 1 else extenso(m, fem) + " mil"
        if r == 0:
            return ms
        return ms + (" e " if r < 100 or r % 100 == 0 else " ") + extenso(r, fem)
    if n < 1_000_000_000:
        m, r = divmod(n, 1_000_000)
        ms = "um milhão" if m == 1 else extenso(m) + " milhões"
        return ms + ("" if r == 0 else (" e " if r < 100 else " ") + extenso(r, fem))
    return " ".join(UNI[int(c)] for c in str(n))


def _decimal(m) -> str:
    inteiro, frac = m.group(1).replace(".", ""), m.group(2)
    fs = extenso(int(frac)) if not frac.startswith("0") else " ".join(UNI[int(c)] for c in frac)
    return f"{extenso(int(inteiro))} vírgula {fs}"


def _data(m) -> str:
    d, mes, ano = int(m.group(1)), int(m.group(2)), m.group(3)
    if not (1 <= d <= 31 and 1 <= mes <= 12):
        return m.group(0)
    s = ("primeiro" if d == 1 else extenso(d)) + " de " + MESES[mes - 1]
    if ano:
        a = int(ano) + (2000 if len(ano) == 2 else 0)
        s += " de " + extenso(a)
    return s


def normalizar(t: str) -> str:
    t = t.replace("\n", " ").replace("—", ", ").replace(" - ", ", ").replace("–", ", ")
    t = re.sub(r"\s*[>→]\s*", ", ", t)
    # datas 19/11 e 19/11/2026
    t = re.sub(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", _data, t)
    # dinheiro R$ 1.299,90
    t = re.sub(r"R\$\s?(\d{1,3}(?:\.\d{3})*|\d+)(?:,(\d{2}))?",
               lambda m: extenso(int(m.group(1).replace(".", ""))) + " reais"
               + ("" if not m.group(2) or m.group(2) == "00" else " e " + extenso(int(m.group(2))) + " centavos"), t)
    # versões do Windows: 24H2 -> vinte e quatro agá dois
    t = re.sub(r"\b(\d{2})H(\d)\b", lambda m: f"{extenso(int(m.group(1)))} agá {extenso(int(m.group(2)))}", t)
    # KB5127648 -> cá bê, cinco um dois sete... (código lido dígito a dígito)
    t = re.sub(r"\bKB\s?(\d{5,})\b", lambda m: "cá bê " + " ".join(UNI[int(c)] for c in m.group(1)), t)
    # placa de vídeo em pares: RTX 4060 -> quarenta sessenta, RX 7600 -> setenta e seis
    t = re.sub(r"\b(RTX|GTX|RX)\s?(\d{2})(\d{2})\b",
               lambda m: f"{m.group(1)} {extenso(int(m.group(2)))} " + (
                   "zero zero" if m.group(3) == "00" and m.group(1) != "RX" else
                   "" if m.group(3) == "00" else
                   ("zero " + UNI[int(m.group(3)[1])] if m.group(3).startswith("0") else extenso(int(m.group(3))))),
               t)
    t = re.sub(r"\b(GTA|Windows|iPhone|Galaxy)\s(V|IV|VI|X|XI)\b",
               lambda m: f"{m.group(1)} " + {"IV": "4", "V": "5", "VI": "6", "X": "10", "XI": "11"}[m.group(2)], t)
    # siglas com número colado (PS5, 4K, 5G) antes dos números soltos
    for k in sorted(SIGLAS, key=len, reverse=True):
        if re.search(r"\d", k):
            t = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", SIGLAS[k], t)
    # número + unidade: 16GB, 144 Hz, 50%
    for u in sorted(UNIDADES, key=len, reverse=True):
        t = re.sub(rf"(\d+(?:,\d+)?)\s?{re.escape(u)}(?![\w])", lambda m, u=u: f"{m.group(1)} {UNIDADES[u]}", t)
    # 2x -> duas vezes
    t = re.sub(r"\b(\d+)x\b", lambda m: extenso(int(m.group(1)), fem=True) + " vezes", t)
    # ordinais 1º 2ª
    ORD = ["", "primeir", "segund", "terceir", "quart", "quint", "sext", "sétim", "oitav", "non", "décim"]
    t = re.sub(r"\b(10|[1-9])([ºª])", lambda m: ORD[int(m.group(1))] + ("o" if m.group(2) == "º" else "a"), t)
    # decimais 2,5
    t = re.sub(r"\b(\d{1,3}(?:\.\d{3})*|\d+),(\d+)\b", _decimal, t)
    # número + substantivo feminino
    t = re.sub(rf"\b(\d{{1,3}}(?:\.\d{{3}})*|\d+)\s+{FEM}\b",
               lambda m: extenso(int(m.group(1).replace(".", "")), fem=True) + " " + m.group(2), t)
    # resto dos números (1.299 -> mil duzentos e noventa e nove; anos 2026 também)
    t = re.sub(r"\b\d{1,3}(?:\.\d{3})+\b|\b\d+\b", lambda m: extenso(int(m.group(0).replace(".", ""))), t)
    # siglas sem número
    for k in sorted(SIGLAS, key=len, reverse=True):
        if not re.search(r"\d", k):
            t = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", SIGLAS[k], t)
    for k in sorted(TERMOS, key=len, reverse=True):
        t = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", TERMOS[k], t, flags=re.I)
    t = re.sub(r"[\"“”*=_#]", "", t)
    t = re.sub(r"\s+([,.!?])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()


if __name__ == "__main__":
    for linha in (sys.argv[1:] or [
        "O GTA 6 saiu em 19/11 só pra PS5 e Xbox Series.",
        "O GTA V chegou ao PC 19 meses depois do console. O RDR 2, uns 13 meses.",
        "Notebook com RTX 4060, 16GB de RAM e tela de 144 Hz por R$ 4.299,90.",
        "A KB5127648 do Windows 11 24H2 deixa o PC 2x mais rápido em 3 dicas.",
        "Bateria de 5.000 mAh carrega 50% em 30 minutos.",
    ]):
        print(f"{linha}\n  -> {normalizar(linha)}")
