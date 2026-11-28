"""Botão "Inscrever no YouTube" da DM: abre o app do YouTube no celular (onde a pessoa já está
logada) em vez do navegador interno do Instagram. Sem o app, cai na página web.

- Android: link intent:// com o pacote do YouTube e fallback pra web.
- iPhone: tenta youtube:// e, se nada abrir em 1,5 s, vai pra web.
- PC: redireciona direto pra web.
"""
import urllib.parse
from http.server import BaseHTTPRequestHandler

CANAL = "UCDdaJ7XIoqfCI-aYctIG4Qw"
WEB = f"https://www.youtube.com/channel/{CANAL}?sub_confirmation=1"
ANDROID = (f"intent://www.youtube.com/channel/{CANAL}?sub_confirmation=1"
           f"#Intent;scheme=https;package=com.google.android.youtube;"
           f"S.browser_fallback_url={urllib.parse.quote(WEB, safe='')};end")
IOS = f"youtube://www.youtube.com/channel/{CANAL}?sub_confirmation=1"

PAGINA = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Dann Tech no YouTube</title>
<style>body{{font-family:system-ui,sans-serif;background:#0f0f0f;color:#fff;display:flex;
min-height:100vh;align-items:center;justify-content:center;margin:0;text-align:center;padding:16px}}
a{{display:inline-block;margin-top:16px;padding:14px 24px;background:#f00;color:#fff;
border-radius:24px;text-decoration:none;font-weight:700}}</style></head><body><div>
<p>Abrindo o canal Dann Tech no YouTube...</p><a href="{web}">Abrir no YouTube</a></div>
<script>location.href={app!r};setTimeout(function(){{location.href={web!r}}},1500);</script>
</body></html>"""


def responder(req: BaseHTTPRequestHandler):
    """Chamado pelo webhook.py em GET /api/yt (o Vercel só tem uma entrada)."""
    ua = (req.headers.get("User-Agent") or "").lower()
    if any(x in ua for x in ("iphone", "ipad", "ipod")):
        corpo = PAGINA.format(app=IOS, web=WEB).encode()
        req.send_response(200)
        req.send_header("Content-Type", "text/html; charset=utf-8")
    else:
        corpo = b""
        req.send_response(302)
        req.send_header("Location", ANDROID if "android" in ua else WEB)
    req.send_header("Cache-Control", "no-store")
    req.end_headers()
    req.wfile.write(corpo)
