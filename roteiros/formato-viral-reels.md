# Formato viral de Reels: o que os 7 de referência têm em comum

Fonte: 7 Reels enviados em 29/11/2026 (legenda pública lida pelo embed; views não aparecem).
Números de curtidas/comentários lidos no dia. Não copiar texto: copiar o **formato**.

| Perfil | Tema | Curtidas | Coment. | Palavra |
|---|---|---|---|---|
| @alidevlab | celular Android vira dock do PC (WinDock) | 17.468 | 6.316 | WinDock |
| @open.source.trend | app de treino self-hosted | 9.822 | 1.497 | GYM |
| @code.xr | carrossel de UI com efeito vidro | 4.241 | 1.272 | Code |
| @hayderdotdev | APK rodando no Windows como programa | 3.645 | 1.421 | APK |
| @tecnored365 | Windows 11 com visual de macOS | 3.520 | 43 | (sem) |
| @fabiojaniolima | skill de IA que edita vídeo | 2.220 | 2.417 | SKILL |
| @xnianstudio | app que organiza a área de trabalho | 81.504 | 366 | (sem) |

## Padrões (FATO, pela legenda)
1. **Ferramenta grátis/open source que faz algo "impossível"**: o tema é sempre um programa ou app, não uma lista de dicas.
2. **Comentário-isca**: 5 de 7 pedem pra comentar uma palavra pra receber o link. Esses têm 30–100% de comentários sobre curtidas (o algoritmo empurra).
3. **Prova social e "sem pegadinha"**: "grátis", "open source", "+10 mil estrelas", "sem conta, sem nuvem".
4. **Legenda = lista de recursos** + compatibilidade (Windows 10/11, Android 7+).
5. O de maior curtida (@xnianstudio) e o de visual (@tecnored365) não pedem comentário: viralizam pela **transformação visual** (antes → depois).

## Como copiar no @dann.tech
- **Novo quadro "Ferramenta grátis"** (~1 em cada 3 Reels): programa/app real, link oficial entregue por DM **só pra quem segue** (`link_dm` no post).
- **Gancho na tela no 1º segundo** com a transformação: "Seu celular vira controle do PC", "Esse programa grátis faz X".
- **Print real** de cada recurso: `assets/prints/<id>/<n>.png` (o `reels_motion.py` usa no lugar da tela animada).
- **CTA falado e escrito**: "Comenta PALAVRA aqui que eu te mando o link no direct". Palavra curta, sem acento.
- **Antes → depois** em tema de visual (área de trabalho limpa, Windows personalizado).
- **Duração**: 25–45 s. Dica longa encolhe pra 1 frase (o gerador faz isso sozinho acima de ~900 caracteres).

## Ideias (fato técnico confirmado; conferir versão/site antes de postar)
| Tema | Gancho | Palavra |
|---|---|---|
| scrcpy: espelha e controla o Android no PC, grátis e open source | "Controle seu celular pelo PC sem instalar nada no celular" | CELULAR |
| LocalSend: manda arquivo entre PC e celular pela rede local, sem internet | "Pare de mandar arquivo pra você mesmo no WhatsApp" | ENVIAR |
| PowerToys (Microsoft, grátis): extrator de texto, seletor de cor, zonas de janela | "O app da Microsoft que deveria vir no Windows" | POWERTOYS |
| Everything: acha qualquer arquivo do PC na hora | "A busca do Windows é lenta. Essa é instantânea" | BUSCA |
| Ventoy: vários ISOs num pendrive só | "Um pendrive com Windows, Linux e ferramentas juntos" | PENDRIVE |
