"""(Lote antigo: aqui o DT Boost ainda é cena falada. Do N052 em diante, DT Boost só na legenda ou card rápido sem fala; ver CLAUDE.md.)
Lote de Reels com roteiro próprio, 15 dias a partir da aprovação (N022 a N051, 2/dia). Grava no reels.json como rascunho.
Estratégia de 05/12/2026: assunto do momento misturado com desempenho de PC, em séries (Parte 1/2/3), voz clonada.
Fatos conferidos em 05/12/2026:
- Muse no Brasil: about.fb.com/br/news/2026/12/muse-o-agente-pessoal-de-ia-da-meta-chega-ao-brasil (03/12) + Exame/Forbes.
- Muse Glimmer: MarkTechPost e gHacks (10-11/08/2026): 30B, Apache 2.0, Hugging Face, GGUF, 4-bit cabe em 24 GB.
- Muse Charm: about.fb.com/news/2026/12/meet-muse-charm + TechRepublic: US$ 299, só EUA, sem ligação.
- Mercado Livre: Tecnoblog, Exame, Jovem Pan (04-05/12): boato no X, empresa nega ("informações falsas").
- Advanced Shader Delivery: PCWorld, Pureinfotech (driver 621.01, Windows 11 24H2+, app Xbox, só jogos que aderirem).
- Auto Shader Compilation: Tom's Hardware, PC Gamer (NVIDIA App beta, DX12, desligado por padrão).
- Dicas de Windows/PC: menus do Windows 11, GPU-Z, CrystalDiskInfo, powercfg (GUID do Desempenho Máximo), fsutil.
DT Boost: só o que o site diz (dtboost.pages.dev), sem número de FPS."""
import json
from pathlib import Path

DT = {"url": "https://dtboost.pages.dev/", "botao": "Baixar DT Boost"}
CANAL = "Mais dicas de Windows, PC e IA no canal Dann Tech no YouTube."
TEMAS = ["neon", "rosa", "creme", "verde"]


def leg(l1, kw, itens, amigo, tags, premio="o link"):
    corpo = "\n".join(f"{i}. {x}" for i, x in enumerate(itens, 1))
    return (f"{l1} 👇\n\nComenta \"{kw}\" que eu te mando {premio} no direct.\n\n{corpo}\n\n"
            f"Salva pra não esquecer e compartilha com aquele amigo que {amigo}.\n\n{CANAL}\n\n{tags}")


def chips(*itens):
    return {"tipo": "chips", "itens": list(itens)}


def passos(*itens):
    return {"tipo": "passos", "itens": list(itens)}


def term(*linhas):
    return {"tipo": "terminal", "linhas": list(linhas)}


def foto(url):
    return {"tipo": "foto", "url": url}


def c(titulo, fala, visual):
    return {"titulo": titulo, "fala": fala, "visual": visual}


def cta(kw, premio="o link"):
    return c("Quer o ==link==?", f"Comenta {kw.lower()} que eu te mando {premio} no direct.", {"tipo": "cta", "premio": premio})


def dt(fala, *itens):
    """Penúltima cena de tema Windows/gamer: vende o DT Boost (só o que o site diz)."""
    return c("O ==DT Boost== ajuda", fala, chips(*(itens or ("Acha o desempenho perdido", "Mede antes e depois", "Grátis"))))


def link(url, botao, texto="Pronto, aqui está 👇", com_dt=False):
    if com_dt:
        return {"botoes": [{"url": url, "botao": botao}, DT], "texto": texto}
    return {"url": url, "botao": botao, "texto": texto}


def so_dt(texto):
    return {"botoes": [DT], "texto": "Pronto, aqui está 👇\n\n" + texto}


L = []


def item(kw, link_dm, legenda, cenas):
    n = 22 + len(L)
    id_ = f"N{n:03d}"
    for cena in cenas:  # pausa antes do nome da ferramenta (a voz corria no nome em inglês)
        cena["fala"] = cena["fala"].replace("Se chama ", "Se chama... ")
    dts = [x for x in cenas if x["titulo"].startswith("O ==DT Boost==")]  # regra: DT Boost na penúltima cena (antes do CTA)
    cenas = [x for x in cenas if x not in dts] + dts
    L.append({"id": id_, "status": "rascunho", "fonte": "roteiro", "video": f"roteiro-{id_}.mp4", "tema": TEMAS[n % 4],
              "palavra_chave": kw, "link_dm": link_dm, "legenda": legenda, "cenas": cenas + [cta(kw)]})


MUSE_URL = "https://about.fb.com/br/news/2026/12/muse-o-agente-pessoal-de-ia-da-meta-chega-ao-brasil/"

# 1 ---------- Muse, parte 1/4 (assunto do momento) ----------
item("MUSE", link(MUSE_URL, "Ver o anúncio", "Pronto, aqui está 👇\n\nTem app pra Android e iPhone, site e dá pra conversar pelo WhatsApp. Precisa ter 18 anos ou mais."),
     leg("Muse da Meta chegou ao Brasil: a IA que faz tarefas por você, até pelo WhatsApp", "MUSE",
         ["Muse, agente de IA da Meta, chegou ao Brasil em 3 de dezembro", "Usa no app (Android e iPhone), no site ou pelo WhatsApp",
          "Compara preço, acompanha pedido e compra ingresso de cinema", "Grátis pra maioria das tarefas, 18 anos ou mais"],
         "vive comparando preço antes de comprar", "#muse #meta #inteligenciaartificial #whatsapp #iagratis"),
     [c("A IA ==Muse== da Meta chegou", "A IA Muse, da Meta, chegou ao Brasil. E ela não só responde, ela faz a tarefa por você.", chips("Chegou dia 3/12", "Em português")),
      c("Onde ==usar==", "Tem app pra Android e iPhone, tem o site, e dá pra conversar com ela pelo WhatsApp.",
        {"tipo": "dispositivos", "rotulos": ["Muse", "WhatsApp"], "sentido": "pc>cel"}),
      c("O que ela ==faz==", "Ela compara preço entre lojas, acompanha um pedido e até compra ingresso de cinema.",
        passos("Compara preços", "Acompanha pedido", "Compra ingresso")),
      c("==Grátis==? Quase tudo", "É grátis pra maioria das tarefas do dia a dia, e precisa ter dezoito anos ou mais.", chips("Grátis no dia a dia", "18+")),
      c("Parte ==1 de 4==", "Na parte dois, eu mostro o que ela pode fazer sozinha e onde ela pede a sua aprovação.", {"tipo": "flash"})])

# 2 ---------- Placa de vídeo pela metade, parte 1/3 ----------
item("PCIE", so_dt("O DT Boost acha o desempenho que o PC está perdendo e mede antes e depois. Na parte 2 eu mostro como conferir o slot."),
     leg("Placa de vídeo rodando pela metade: o slot errado na placa-mãe pode tirar desempenho", "PCIE",
         ["Muita placa-mãe tem o 2º slot com só 4 linhas, não 16", "A placa de vídeo vai no slot mais perto do processador", "O DT Boost acha o desempenho que o PC está perdendo"],
         "montou o PC sozinho", "#placadevideo #pcgamer #fps #montarpc #dicasdepc"),
     [c("Sua ==placa de vídeo== pode estar pela metade", "Sua placa de vídeo pode estar rodando pela metade, só por causa do slot.", {"tipo": "gpu", "uso": 50}),
      c("Slot ==igual==, velocidade não", "Em muita placa-mãe, o segundo slot grande parece igual, mas só tem quatro linhas em vez de dezesseis.",
        chips("Slot 1: x16", "Slot 2: x4")),
      c("O slot ==certo==", "A placa de vídeo vai no slot de cima, o mais perto do processador. Confere no manual da placa-mãe.",
        passos("Abre o manual", "Acha o slot x16", "Coloca a placa nele")),
      dt("O DT Boost, programa aqui do canal, acha o desempenho que o PC está perdendo e mede o antes e depois."),
      c("Parte ==1 de 3==", "Na parte dois, eu mostro como conferir isso em dez segundos, sem abrir o PC.", {"tipo": "flash"})])

# 3 ---------- Muse, parte 2/4 ----------
item("TAREFAS", link(MUSE_URL, "Ver o anúncio", "Pronto, aqui está 👇\n\nA lista de parceiros fica nas configurações do app Muse."),
     leg("Muse da Meta: o que a IA faz sozinha e quando ela pede a sua aprovação antes de comprar", "TAREFAS",
         ["Continua trabalhando com o app fechado", "Pede aprovação antes de comprar ou mandar e-mail", "Mais de 20 parceiros no Brasil, lista no app"],
         "tem medo de IA mexendo no cartão", "#muse #meta #inteligenciaartificial #agentedeia #tecnologia"),
     [c("A ==Muse== compra por você?", "A Muse, da Meta, pode fazer compra por você? Pode, mas com uma trava.", chips("Compra", "Com trava")),
      c("Ela pede ==aprovação==", "Antes de qualquer ação sensível, tipo comprar ou mandar e-mail, ela pede a sua aprovação.",
        passos("Você pede", "Ela prepara", "Você aprova", "Ela faz")),
      c("Trabalha com o ==app fechado==", "Ela continua trabalhando com o app fechado e te chama quando precisa de você.", chips("App fechado", "Ela te avisa")),
      c("==20 parceiros== no Brasil", "Ela chegou com mais de vinte parceiros, de compras, viagens e entretenimento. A lista fica no app.",
        {"tipo": "contador", "valor": 20, "rotulo": "parceiros no Brasil"}),
      c("Parte ==2 de 4==", "Na parte três, a IA da Meta que roda de graça no seu PC.", {"tipo": "flash"})])

# 4 ---------- Placa de vídeo, parte 2/3: GPU-Z ----------
item("GPUZ", link("https://www.techpowerup.com/gpuz/", "Baixar GPU-Z", "Pronto, aqui está 👇\n\nNo GPU-Z, olha o campo Bus Interface com o jogo aberto.", com_dt=True),
     leg("Como saber se a placa de vídeo está no slot certo: o GPU-Z mostra em 10 segundos", "GPUZ",
         ["GPU-Z é grátis e não precisa instalar", "Campo Bus Interface: o certo é x16 @ x16", "Parado ele mostra menos: confere com o jogo aberto"],
         "acha que a placa de vídeo tá rendendo pouco", "#gpuz #placadevideo #pcgamer #nvidia #dicasdepc"),
     [c("Sua placa tá em ==x16==?", "Quer saber se a sua placa de vídeo tá no slot certo? Dá pra ver em dez segundos.", chips("x16", "ou x4?")),
      c("Se chama ==GPU-Z==", "Se chama GPU-Z. É grátis e nem precisa instalar.", foto("https://www.techpowerup.com/gpuz/")),
      c("Olha o ==Bus Interface==", "Olha o campo Bus Interface. O certo é aparecer x16 nos dois lados.",
        term("Bus Interface", "PCIe x16 4.0 @ x16 4.0", "OK: rodando em x16")),
      c("Parado mostra ==menos==", "Com o PC parado ele pode mostrar menos, pra economizar energia. Confere com um jogo aberto.", chips("Parado: economia", "No jogo: real")),
      dt("Se o PC ainda tiver lento, o DT Boost, programa aqui do canal, acha o desempenho perdido e mede antes e depois."),
      c("Parte ==2 de 3==", "Na parte três, o erro do cabo do monitor que deixa a placa de vídeo parada.", {"tipo": "flash"})])

# 5 ---------- Mercado Livre, parte 1/2 (assunto do momento) ----------
item("VAZAMENTO", link("https://haveibeenpwned.com/", "Conferir meu e-mail", "Pronto, aqui está 👇\n\nColoca o seu e-mail e vê se ele apareceu em algum vazamento conhecido."),
     leg("Mercado Livre vazou dados? A empresa nega o boato que viralizou no X: o que se sabe", "VAZAMENTO",
         ["Boato de vazamento no Mercado Livre circulou no X", "A empresa negou e chamou de informação falsa", "Golpista aproveita boato: cuidado com SMS e e-mail"],
         "compra tudo no Mercado Livre", "#mercadolivre #vazamentodedados #golpe #seguranca #tecnologia"),
     [c("==Mercado Livre== vazou dados?", "Mercado Livre vazou dados de cartão? Circulou esse boato no X essa semana.", chips("Boato no X", "Cartão?")),
      c("A empresa ==nega==", "O Mercado Livre negou e disse que a informação é falsa. Até agora ninguém mostrou prova.", chips("Nota oficial", "Sem prova")),
      c("O ==golpe== vem depois", "O perigo é o golpista aproveitar o boato pra mandar SMS ou e-mail falso pedindo dados.",
        passos("Boato viraliza", "Chega SMS falso", "Pede seus dados", "Não clica")),
      c("Não clica em ==link==", "Não clica em link de mensagem. Entra direto no app oficial se quiser conferir.", {"tipo": "flash"}),
      c("Parte ==1 de 2==", "Na parte dois, eu mostro como ver se o seu e-mail já apareceu em algum vazamento.", chips("Parte 2", "Seu e-mail vazou?"))])

# 6 ---------- Placa de vídeo, parte 3/3: cabo na placa-mãe ----------
item("SAIDA", so_dt("O DT Boost acha o desempenho que o PC está perdendo e mede antes e depois."),
     leg("Cabo do monitor na placa-mãe: o erro que deixa a placa de vídeo parada no PC gamer", "SAIDA",
         ["Cabo na saída da placa-mãe usa o vídeo integrado", "O cabo vai na saída da placa de vídeo, embaixo, na horizontal", "O DT Boost mede o desempenho antes e depois"],
         "acabou de montar o PC gamer", "#pcgamer #placadevideo #monitor #fps #dicasdepc"),
     [c("Seu cabo tá no ==lugar errado==?", "Esse erro faz muita gente jogar sem usar a placa de vídeo.", {"tipo": "gpu", "uso": 0}),
      c("Duas ==saídas== de vídeo", "Atrás do PC tem duas saídas: a da placa-mãe, em pé, e a da placa de vídeo, deitada, mais embaixo.",
        chips("Placa-mãe: em pé", "Placa de vídeo: deitada")),
      c("O ==certo==", "O cabo do monitor vai na saída da placa de vídeo. Na da placa-mãe, a imagem sai pelo vídeo integrado.",
        passos("Desliga o PC", "Tira da placa-mãe", "Liga na placa de vídeo")),
      dt("Depois disso, o DT Boost, programa aqui do canal, acha o desempenho que ainda falta e mede o antes e depois."),
      c("Série ==completa==", "Essa foi a parte três da série da placa de vídeo pela metade.", {"tipo": "flash"})])

# 7 ---------- Mercado Livre, parte 2/2 ----------
item("VAZOU", link("https://haveibeenpwned.com/", "Conferir meu e-mail", "Pronto, aqui está 👇\n\nSe aparecer vazamento: troca a senha e liga a verificação em duas etapas."),
     leg("Como saber se seus dados vazaram: confere o seu e-mail de graça em 1 minuto", "VAZOU",
         ["Have I Been Pwned mostra se o seu e-mail apareceu em vazamento", "Apareceu? Troca a senha e não repete senha", "Liga a verificação em duas etapas"],
         "usa a mesma senha em tudo", "#vazamentodedados #seguranca #senha #golpe #dicas"),
     [c("Seus ==dados vazaram==?", "Quer saber se os seus dados já vazaram? Dá pra conferir o seu e-mail de graça.", chips("E-mail", "Vazou?")),
      c("Se chama ==Have I Been Pwned==", "Se chama Have I Been Pwned. Você coloca o e-mail e ele mostra em quais vazamentos ele apareceu.",
        passos("Abre o site", "Coloca o e-mail", "Vê os vazamentos")),
      c("Apareceu? ==Troca a senha==", "Apareceu? Troca a senha daquele site e de onde você repetiu a mesma senha.", passos("Troca a senha", "Não repete senha")),
      c("Liga as ==duas etapas==", "E liga a verificação em duas etapas. Aí só a senha não basta pra entrar.", chips("Verificação em 2 etapas", "Mais seguro")),
      c("Série ==completa==", "Essa foi a parte dois. Salva pra conferir o e-mail da família também.", {"tipo": "flash"})])

# 8 ---------- Plano de energia, parte 1/3 ----------
item("ENERGIA", so_dt("O DT Boost acha o desempenho que o PC está perdendo, corrige só o que você marcar e mede antes e depois."),
     leg("PC lento no modo economia: o plano de energia do Windows pode estar segurando seu PC", "ENERGIA",
         ["Configurações > Sistema > Energia > Modo de energia", "Escolhe Melhor desempenho", "O DT Boost mede o antes e depois"],
         "reclama que o PC tá lento", "#pclento #windows11 #desempenho #pcgamer #dicasdepc"),
     [c("PC lento no ==modo economia==", "Seu PC pode estar lento porque o Windows tá economizando energia.", chips("Economia", "PC lento")),
      c("Onde ==ver==", "Vai em Configurações, Sistema, Energia, e olha o Modo de energia.", passos("Configurações", "Sistema", "Energia", "Modo de energia")),
      c("Escolhe ==Melhor desempenho==", "Se tiver em economia ou equilibrado, escolhe Melhor desempenho.", chips("Equilibrado", "Melhor desempenho")),
      dt("O DT Boost, programa aqui do canal, acha esse tipo de ajuste, corrige só o que você marcar e mede o antes e depois."),
      c("Parte ==1 de 3==", "Na parte dois, o modo escondido do Windows que nem aparece no menu.", {"tipo": "flash"})])

# 9 ---------- Muse, parte 3/4: Glimmer no PC ----------
item("GLIMMER", link("https://www.marktechpost.com/2026/08/10/meta-ai-releases-muse-glimmer/", "Ler sobre o Glimmer",
                     "Pronto, aqui está 👇\n\nOs arquivos ficam no Hugging Face. A versão reduzida pede placa de vídeo com uns 24 GB."),
     leg("IA da Meta de graça no seu PC: o Muse Glimmer roda numa placa de vídeo, sem internet", "GLIMMER",
         ["Modelo aberto da Meta, licença Apache 2.0", "Arquivos no Hugging Face, inclusive em GGUF", "Versão reduzida cabe em placa de vídeo de 24 GB"],
         "quer IA sem mandar nada pra nuvem", "#muse #meta #iagratis #inteligenciaartificial #placadevideo"),
     [c("A IA da ==Meta== no seu PC", "A Meta liberou uma IA que roda no seu PC, de graça.", chips("Grátis", "No seu PC")),
      c("Se chama ==Muse Glimmer==", "Se chama Muse Glimmer. É um modelo aberto, com licença Apache, que pode até usar no trabalho.",
        chips("Modelo aberto", "Apache 2.0", "30 bilhões")),
      c("Do que ==precisa==", "A versão reduzida cabe numa placa de vídeo de vinte e quatro gigas. Não é pra qualquer PC.",
        {"tipo": "gpu", "uso": 92}),
      c("Como ==rodar==", "Os arquivos estão no Hugging Face, inclusive em GGUF, o formato que programas como o LM Studio abrem.",
        passos("Hugging Face", "Baixa o GGUF", "Abre no LM Studio")),
      c("Parte ==3 de 4==", "Na parte quatro, o aparelhinho da Meta que é só pra essa IA.", {"tipo": "flash"})])

# 10 ---------- Plano de energia, parte 2/3: Desempenho Máximo ----------
item("DESEMPENHO", so_dt("Comando (Terminal como administrador):\npowercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61\n\nDepois escolhe Desempenho Máximo em Opções de Energia."),
     leg("Desempenho Máximo no Windows: o plano de energia escondido que libera tudo no PC", "DESEMPENHO",
         ["Plano Desempenho Máximo vem escondido no Windows", "Um comando no Terminal como administrador mostra ele", "Gasta mais energia: melhor em PC de mesa"],
         "tem PC de mesa e quer tirar tudo dele", "#windows11 #desempenho #pcgamer #pclento #dicasdepc"),
     [c("O plano ==escondido== do Windows", "O Windows tem um plano de energia escondido, que nem aparece no menu.", chips("Escondido", "Desempenho Máximo")),
      c("Abre o ==Terminal==", "Abre o Terminal como administrador e cola esse comando.",
        term("> powercfg -duplicatescheme", "  e9a42b02-d5df-448d-aa00-03f14749eb61", "Desempenho Máximo criado")),
      c("Escolhe ==ele==", "Depois vai em Opções de Energia, no Painel de Controle, e escolhe Desempenho Máximo.",
        passos("Painel de Controle", "Opções de Energia", "Desempenho Máximo")),
      c("Gasta ==mais energia==", "Ele gasta mais energia. Vale mais em PC de mesa do que em notebook.", chips("PC de mesa: sim", "Notebook: cuidado")),
      dt("E o DT Boost, programa aqui do canal, mede o antes e depois pra você ver se valeu e desfaz se não gostar."),
      c("Parte ==2 de 3==", "Na parte três, o erro do notebook que tira desempenho no jogo.", {"tipo": "flash"})])

# 11 ---------- Shader, parte 1/2 (assunto do momento) ----------
item("SHADER", so_dt("Pra usar: Windows 11 24H2 ou mais novo, placa RTX com driver 621.01 ou mais novo e o app Xbox. Só nos jogos que aderirem."),
     leg("Jogo travando no começo? NVIDIA e Microsoft lançaram o Advanced Shader Delivery contra o stutter", "SHADER",
         ["Shader já vem compilado junto com o download do jogo", "Precisa de Windows 11 24H2, RTX com driver 621.01 e app Xbox", "Por enquanto, só em alguns jogos"],
         "odeia jogo travando na primeira partida", "#stutter #nvidia #windows11 #pcgamer #fps"),
     [c("Jogo ==travando== no começo?", "Sabe aquela travada no começo do jogo, compilando shader? A NVIDIA e a Microsoft querem acabar com isso.",
        {"tipo": "fps", "media": 90, "low": 20, "picos": True}),
      c("Shader já ==pronto==", "Com o Advanced Shader Delivery, o shader já vem pronto junto com o download do jogo.",
        passos("Baixa o jogo", "Shader já vem pronto", "Menos travada")),
      c("O que ==precisa==", "Precisa de Windows 11 24H2, placa RTX com driver novo e o app Xbox.", chips("Windows 11 24H2", "RTX + driver 621.01", "App Xbox")),
      c("Só em ==alguns jogos==", "Por enquanto funciona só nos jogos que aderirem. Não resolve todo tipo de travada.", chips("Alguns jogos", "Não é mágica")),
      dt("Pras outras travadas, o DT Boost, programa aqui do canal, acha o desempenho que o PC está perdendo e mede antes e depois."),
      c("Parte ==1 de 2==", "Na parte dois, a opção do app da NVIDIA que vale pra muito mais jogo.", {"tipo": "flash"})])

# 12 ---------- Plano de energia, parte 3/3: notebook na tomada ----------
item("TOMADA", so_dt("O DT Boost acha o desempenho que o notebook está perdendo e mede antes e depois. É leve até em PC de 4 GB."),
     leg("Notebook gamer lento no jogo? Na bateria ele corta desempenho: jogue na tomada", "TOMADA",
         ["Na bateria, o notebook reduz o desempenho pra durar mais", "Joga na tomada, com o carregador original", "Modo de energia em Melhor desempenho"],
         "joga no notebook na cama", "#notebookgamer #fps #windows11 #pcgamer #dicasdepc"),
     [c("Notebook ==lento no jogo==?", "Seu notebook roda mal no jogo? Olha onde ele tá ligado.", chips("Na bateria?", "Na tomada?")),
      c("Bateria ==corta== desempenho", "Na bateria, o notebook diminui o desempenho pra bateria durar mais.", {"tipo": "fps", "media": 38, "low": 22}),
      c("Joga na ==tomada==", "Pra jogar, liga na tomada, com o carregador original, e põe o modo de energia em Melhor desempenho.",
        passos("Na tomada", "Carregador original", "Melhor desempenho")),
      dt("O DT Boost, programa aqui do canal, é leve até em PC de quatro gigas e mede o antes e depois."),
      c("Série ==completa==", "Essa foi a parte três da série de energia. Salva pra não esquecer.", {"tipo": "flash"})])

# 13 ---------- Shader, parte 2/2: Auto Shader Compilation ----------
item("COMPILAR", link("https://www.nvidia.com/pt-br/software/nvidia-app/", "Baixar NVIDIA App",
                      "Pronto, aqui está 👇\n\nNo NVIDIA App: Configurações > Sobre > ativa os recursos beta. Depois Gráficos > Configurações globais > Cache de shader.", com_dt=True),
     leg("NVIDIA App: a opção beta que compila shader sozinha e diminui travada em jogo DX12", "COMPILAR",
         ["Auto Shader Compilation, recurso beta do NVIDIA App", "Recompila shader sozinho depois de atualizar o driver", "Só jogos DirectX 12 e vem desligado"],
         "tem placa NVIDIA e joga no PC", "#nvidia #nvidiaapp #stutter #pcgamer #fps"),
     [c("Uma opção ==escondida== da NVIDIA", "O app da NVIDIA tem uma opção nova que diminui travada em jogo. E ela vem desligada.", chips("NVIDIA App", "Vem desligada")),
      c("Se chama ==Auto Shader Compilation==", "Se chama Auto Shader Compilation. Depois de atualizar o driver, ele recompila os shaders sozinho.",
        passos("Atualiza o driver", "Ele recompila sozinho", "Jogo abre sem travar")),
      c("Liga o ==beta==", "No NVIDIA App, vai em Configurações, Sobre, e liga os recursos beta.", passos("Configurações", "Sobre", "Recursos beta")),
      c("Liga o ==cache==", "Depois, em Gráficos, Configurações globais, Cache de shader. Vale pra jogo DirectX doze.",
        chips("Gráficos", "Cache de shader", "Só DX12")),
      dt("E o DT Boost, programa aqui do canal, acha o resto do desempenho que o PC está perdendo."),
      c("Série ==completa==", "Essa foi a parte dois da série de travada em jogo.", {"tipo": "flash"})])

# 14 ---------- SSD, parte 1/3 ----------
item("SSDLENTO", so_dt("O DT Boost acha o desempenho que o PC está perdendo e mede antes e depois."),
     leg("SSD lento? SSD quase cheio perde velocidade: deixe espaço livre no disco", "SSDLENTO",
         ["SSD lotado fica mais lento pra gravar", "Deixa uma folga de espaço livre", "O DT Boost mede o antes e depois"],
         "tem o SSD sempre no vermelho", "#ssd #pclento #windows11 #armazenamento #dicasdepc"),
     [c("Seu ==SSD== tá lento?", "Seu SSD ficou lento com o tempo? Olha quanto espaço sobrou.", {"tipo": "ssd", "saude": 96}),
      c("Cheio = ==mais lento==", "SSD quase cheio fica mais lento pra gravar, porque sobra menos espaço pra ele trabalhar.", chips("Barra vermelha", "Mais lento")),
      c("Deixa ==folga==", "Deixa uma folga. Tira jogo que você não joga e arquivo grande que não usa.", passos("Este Computador", "Olha a barra", "Libera espaço")),
      dt("O DT Boost, programa aqui do canal, acha o desempenho perdido e mede o antes e depois."),
      c("Parte ==1 de 3==", "Na parte dois, um comando que mostra se o SSD tá se limpando sozinho.", {"tipo": "flash"})])

# 15 ---------- Muse, parte 4/4: Charm ----------
item("CHARM", link("https://about.fb.com/news/2026/12/meet-muse-charm-the-on-the-go-device-made-just-for-your-muse/", "Ver o Muse Charm",
                   "Pronto, aqui está 👇\n\nPor enquanto ele só é vendido nos Estados Unidos."),
     leg("Muse Charm: o aparelho de US$ 299 da Meta que é só pra conversar com a IA", "CHARM",
         ["Aparelho de chaveiro com tela pequena e duas câmeras", "Custa US$ 299 e só é vendido nos Estados Unidos", "Não faz ligação nem manda SMS"],
         "compra todo gadget novo", "#muse #meta #gadgets #inteligenciaartificial #tecnologia"),
     [c("O aparelho da ==Meta== pra IA", "A Meta lançou um aparelho que é só pra conversar com a IA dela.", chips("Muse Charm", "Gadget")),
      c("Cabe no ==chaveiro==", "Ele cabe no chaveiro, tem uma telinha de duas polegadas e duas câmeras.", chips("Tela de 2\"", "2 câmeras", "Chaveiro")),
      c("Não é ==celular==", "Não faz ligação nem manda SMS. É só pra falar com a Muse.", chips("Sem ligação", "Sem SMS")),
      c("==US$ 299==, só nos EUA", "Custa duzentos e noventa e nove dólares e, por enquanto, só é vendido nos Estados Unidos.",
        {"tipo": "contador", "valor": 299, "rotulo": "dólares, só nos EUA"}),
      c("Série ==completa==", "Essa foi a parte quatro da série da Muse. Você usaria?", {"tipo": "flash"})])

# 16 ---------- SSD, parte 2/3: TRIM ----------
item("TRIM", so_dt("Comando (Terminal):\nfsutil behavior query DisableDeleteNotify\n\nNTFS DisableDeleteNotify = 0 quer dizer TRIM ligado."),
     leg("SSD lento: confere se o TRIM está ligado no Windows com um comando", "TRIM",
         ["TRIM avisa o SSD o que pode limpar", "fsutil behavior query DisableDeleteNotify", "Resultado 0 = TRIM ligado"],
         "nunca mexeu no SSD", "#ssd #trim #windows11 #pclento #dicasdepc"),
     [c("Seu SSD se ==limpa sozinho==?", "Seu SSD tá se limpando sozinho? Um comando mostra.", {"tipo": "ssd", "saude": 98}),
      c("Se chama ==TRIM==", "Se chama TRIM. Ele avisa o SSD o que pode ser apagado, e isso ajuda a manter a velocidade.", chips("TRIM", "Mantém a velocidade")),
      c("O ==comando==", "Abre o Terminal e digita esse comando.",
        term("> fsutil behavior query DisableDeleteNotify", "NTFS DisableDeleteNotify = 0", "0 = TRIM ligado")),
      c("Deu ==1==?", "Se der um, o TRIM tá desligado. No Otimizar Unidades, o Windows também otimiza o SSD.", passos("Deu 0: tudo certo", "Deu 1: desligado", "Otimizar Unidades")),
      dt("E o DT Boost, programa aqui do canal, acha o desempenho que ainda falta e mede antes e depois."),
      c("Parte ==2 de 3==", "Na parte três, como ver a saúde do seu SSD.", {"tipo": "flash"})])

# 17 ---------- DLSS, parte 1/3 ----------
item("DLSS", so_dt("O DT Boost acha o desempenho que o PC está perdendo e mede antes e depois."),
     leg("O que é DLSS e como ganhar FPS na placa NVIDIA RTX sem trocar de placa", "DLSS",
         ["DLSS renderiza em resolução menor e a IA aumenta", "Funciona em placa RTX, no jogo que tiver a opção", "Modo Qualidade é o melhor ponto de partida"],
         "joga com placa RTX e nunca ligou o DLSS", "#dlss #nvidia #fps #pcgamer #placadevideo"),
     [c("O que é ==DLSS==?", "Você tem placa NVIDIA RTX e nunca ligou o DLSS? Tá deixando FPS na mesa.", {"tipo": "fps", "media": 62, "low": 48}),
      c("A IA ==aumenta== a imagem", "O jogo roda numa resolução menor e a IA aumenta a imagem. Aí sobra FPS.",
        passos("Roda em menos pixels", "A IA aumenta", "Mais FPS")),
      c("Onde ==liga==", "Fica nas opções gráficas do jogo. Começa pelo modo Qualidade.", chips("Qualidade", "Balanceado", "Desempenho")),
      dt("E o DT Boost, programa aqui do canal, acha o desempenho que o Windows está perdendo e mede antes e depois."),
      c("Parte ==1 de 3==", "Na parte dois, o Frame Generation, e por que ele não é FPS de verdade.", {"tipo": "flash"})])

# 18 ---------- SSD, parte 3/3: saúde ----------
item("SAUDESSD", link("https://crystalmark.info/en/software/crystaldiskinfo/", "Baixar CrystalDisk",
                      "Pronto, aqui está 👇\n\nNo CrystalDiskInfo, olha a Saúde e a Temperatura do SSD.", com_dt=True),
     leg("Saúde do SSD: como ver se o seu SSD está bom ou perto de dar problema, de graça", "SAUDESSD",
         ["CrystalDiskInfo é grátis", "Mostra a saúde em porcentagem e a temperatura", "Alerta amarelo: faz backup já"],
         "nunca fez backup", "#ssd #crystaldiskinfo #backup #pc #dicasdepc"),
     [c("Seu SSD tá com ==saúde==?", "Seu SSD tá bom ou perto de dar problema? Dá pra ver de graça.", {"tipo": "ssd", "saude": 87}),
      c("Se chama ==CrystalDiskInfo==", "Se chama CrystalDiskInfo. Ele mostra a saúde em porcentagem e a temperatura.",
        foto("https://crystalmark.info/en/software/crystaldiskinfo/")),
      c("==Amarelo==? Backup", "Se aparecer alerta em amarelo, faz backup dos seus arquivos já.", chips("Azul: bom", "Amarelo: backup já")),
      dt("E o DT Boost, programa aqui do canal, acha o desempenho que o PC está perdendo e mede antes e depois."),
      c("Série ==completa==", "Essa foi a parte três da série do SSD lento.", {"tipo": "flash"})])

# 19 ---------- DLSS, parte 2/3: Frame Generation ----------
item("FRAMEGEN", so_dt("O DT Boost acha o desempenho que o PC está perdendo e mede antes e depois."),
     leg("Frame Generation da NVIDIA: mais FPS na tela, mas não é FPS de verdade, entenda", "FRAMEGEN",
         ["Frame Generation cria quadros entre os quadros reais", "Funciona nas RTX 40 e 50", "Não diminui o atraso: melhor com FPS já bom"],
         "acha que FPS alto é tudo", "#framegeneration #dlss #nvidia #fps #pcgamer"),
     [c("FPS ==dobrou==? Calma", "Ligou o Frame Generation e o FPS dobrou? Calma, não é bem assim.", {"tipo": "fps", "media": 120, "low": 60}),
      c("Quadro ==inventado==", "Ele cria quadros novos entre os quadros reais. A tela fica mais lisa.", passos("Quadro real", "Quadro da IA", "Quadro real")),
      c("O atraso ==fica==", "Mas o atraso do comando não diminui. Funciona melhor quando o jogo já roda bem.", chips("Mais liso", "Mesmo atraso")),
      c("Quem ==tem==", "Funciona nas placas RTX quarenta e cinquenta, no jogo que tiver a opção.", chips("RTX 40", "RTX 50")),
      dt("E o DT Boost, programa aqui do canal, acha o desempenho real que o PC está perdendo."),
      c("Parte ==2 de 3==", "Na parte três, a chave do Windows que o Frame Generation precisa ligada.", {"tipo": "flash"})])

# 20 ---------- Windows lento depois de atualizar, parte 1/2 ----------
item("LENTIDAO", so_dt("O DT Boost acha o desempenho que o PC está perdendo, mede antes e depois e desfaz tudo se você quiser."),
     leg("Windows 11 lento depois de atualizar? Por que acontece e o que fazer primeiro", "LENTIDAO",
         ["Depois de atualização grande, o Windows faz tarefas em segundo plano", "Deixa o PC ligado um tempo e reinicia", "Confere o driver da placa de vídeo"],
         "atualizou o Windows e se arrependeu", "#windows11 #pclento #windowsupdate #atualizacao #dicasdepc"),
     [c("Atualizou e ficou ==lento==?", "O Windows atualizou e o PC ficou lento? Isso tem explicação.", chips("Atualizou", "Ficou lento")),
      c("Trabalho em ==segundo plano==", "Depois de uma atualização grande, o Windows faz tarefas em segundo plano por um tempo.",
        {"tipo": "gerenciador", "aba": "Disco", "total": "100%", "campos": [["Windows Update", "ativo"], ["Indexação", "ativo"], ["Antivírus", "verificando"]], "destaque": 0}),
      c("O que ==fazer==", "Deixa o PC ligado um tempo, reinicia, e confere se o driver da placa de vídeo continua o certo.",
        passos("Deixa ligado", "Reinicia", "Confere o driver")),
      dt("O DT Boost, programa aqui do canal, acha o desempenho que o PC perdeu, mede antes e depois e desfaz tudo se você quiser."),
      c("Parte ==1 de 2==", "Na parte dois, como desfazer a atualização se nada resolver.", {"tipo": "flash"})])

# 21 ---------- DLSS, parte 3/3: HAGS ----------
item("HAGS", so_dt("Caminho: Configurações > Sistema > Tela > Gráficos > Alterar configurações padrão de gráficos > Agendamento de GPU acelerado por hardware. Reinicia depois."),
     leg("Agendamento de GPU acelerado por hardware: a chave do Windows 11 que o Frame Generation precisa", "HAGS",
         ["Configurações > Sistema > Tela > Gráficos", "Liga o Agendamento de GPU acelerado por hardware", "Reinicia o PC depois"],
         "tem placa RTX e quer usar o Frame Generation", "#windows11 #nvidia #framegeneration #fps #pcgamer"),
     [c("Uma ==chave== do Windows", "Tem uma chave no Windows que o Frame Generation da NVIDIA precisa ligada.", chips("Windows 11", "Frame Generation")),
      c("O ==nome== é grande", "O nome é Agendamento de GPU acelerado por hardware.", {"tipo": "flash"}),
      c("Onde ==fica==", "Vai em Configurações, Sistema, Tela, Gráficos, e abre as configurações padrão de gráficos.",
        passos("Sistema", "Tela", "Gráficos", "Configurações padrão")),
      c("Liga e ==reinicia==", "Liga a chave e reinicia o PC.", chips("Ligado", "Reinicia")),
      dt("E o DT Boost, programa aqui do canal, acha o resto do desempenho perdido e mede antes e depois."),
      c("Série ==completa==", "Essa foi a parte três da série do DLSS.", {"tipo": "flash"})])

# 22 ---------- Windows lento depois de atualizar, parte 2/2 ----------
item("DESFAZER", so_dt("Atualização pequena: Windows Update > Histórico de atualizações > Desinstalar atualizações.\nAtualização grande: Sistema > Recuperação > Voltar (só nos primeiros 10 dias)."),
     leg("Como desinstalar atualização do Windows 11 que deixou o PC lento, passo a passo", "DESFAZER",
         ["Windows Update > Histórico > Desinstalar atualizações", "Atualização grande: Sistema > Recuperação > Voltar", "Voltar só aparece nos primeiros 10 dias"],
         "vive tendo problema depois do Windows Update", "#windows11 #windowsupdate #pclento #atualizacao #dicasdepc"),
     [c("Dá pra ==desfazer== a atualização", "A atualização deixou o PC ruim? Dá pra desfazer.", chips("Atualização ruim", "Desfaz")),
      c("Atualização ==pequena==", "Vai em Windows Update, Histórico de atualizações, Desinstalar atualizações.",
        passos("Windows Update", "Histórico", "Desinstalar atualizações")),
      c("Atualização ==grande==", "Se foi atualização grande, vai em Sistema, Recuperação, Voltar.", passos("Sistema", "Recuperação", "Voltar")),
      c("Só ==10 dias==", "Esse Voltar só aparece nos primeiros dez dias. Depois some.", {"tipo": "contador", "valor": 10, "rotulo": "dias pra voltar"}),
      dt("O DT Boost, programa aqui do canal, também desfaz tudo o que ele mexer, se você quiser."),
      c("Série ==completa==", "Essa foi a parte dois. Salva pra próxima atualização.", {"tipo": "flash"})])

# 23 ---------- VRAM ----------
item("VRAM", so_dt("No Gerenciador de Tarefas > Desempenho > GPU, olha a Memória dedicada da GPU com o jogo aberto."),
     leg("Jogo travando com placa boa? Pode ser falta de VRAM: veja no Gerenciador de Tarefas", "VRAM",
         ["Textura no máximo enche a memória da placa de vídeo", "Gerenciador de Tarefas > Desempenho > GPU > Memória dedicada", "Lotou? Baixa a textura um nível"],
         "coloca tudo no ultra", "#vram #placadevideo #fps #pcgamer #dicasdepc"),
     [c("Travando com ==placa boa==?", "O jogo trava mesmo com placa boa? Pode ser a memória da placa de vídeo.", {"tipo": "fps", "media": 70, "low": 15, "picos": True}),
      c("Se chama ==VRAM==", "Essa memória se chama VRAM. Textura no máximo enche ela rapidinho.", chips("Textura ultra", "VRAM cheia")),
      c("Onde ==ver==", "No Gerenciador de Tarefas, em Desempenho, GPU, olha a memória dedicada com o jogo aberto.",
        {"tipo": "gerenciador", "aba": "GPU", "total": "8,0 GB", "campos": [["Memória dedicada", "7,8 / 8,0 GB"], ["Uso", "97%"]], "destaque": 0}),
      c("Lotou? ==Baixa a textura==", "Se tá no limite, baixa a textura um nível. Quase não muda a imagem e para a travada.", chips("Ultra", "Alto")),
      dt("E o DT Boost, programa aqui do canal, acha o desempenho que o Windows está perdendo e mede antes e depois.")])

# 24 ---------- Modo de Jogo ----------
item("MODOJOGO", so_dt("Caminho: Configurações > Jogos > Modo de Jogo."),
     leg("Modo de Jogo do Windows 11: onde fica e por que deixar ligado no PC gamer", "MODOJOGO",
         ["Configurações > Jogos > Modo de Jogo", "Prioriza o jogo e segura o Windows Update durante a partida", "Vem ligado: confere se ninguém desligou"],
         "joga no PC e nunca abriu as configurações", "#windows11 #pcgamer #fps #modojogo #dicasdepc"),
     [c("O ==Modo de Jogo== tá ligado?", "O Modo de Jogo do Windows tá ligado no seu PC?", chips("Ligado?", "Desligado?")),
      c("O que ele ==faz==", "Ele dá prioridade pro jogo e segura o Windows Update de instalar coisa no meio da partida.",
        passos("Prioriza o jogo", "Segura atualização")),
      c("Onde ==fica==", "Vai em Configurações, Jogos, Modo de Jogo. Ele vem ligado, mas confere.", passos("Configurações", "Jogos", "Modo de Jogo")),
      dt("E o DT Boost, programa aqui do canal, acha o resto do desempenho perdido e mede o antes e depois.")])

# 25 ---------- Limitar FPS ----------
item("LIMITAR", so_dt("No Painel de Controle da NVIDIA: Gerenciar configurações 3D > Taxa máxima de quadros."),
     leg("Limitar o FPS deixa o jogo mais liso e a placa mais fria: como fazer na NVIDIA", "LIMITAR",
         ["FPS pulando muito dá sensação de travada", "Painel de Controle da NVIDIA > Taxa máxima de quadros", "Limita perto da taxa do seu monitor"],
         "joga com FPS pulando", "#fps #nvidia #pcgamer #placadevideo #dicasdepc"),
     [c("==Menos FPS==, jogo melhor?", "Limitar o FPS pode deixar o jogo mais liso. Parece estranho, mas faz sentido.", {"tipo": "fps", "media": 140, "low": 60, "picos": True}),
      c("FPS ==pulando==", "FPS pulando de cento e quarenta pra sessenta dá sensação de travada. Estável é melhor.", chips("Pulando: travado", "Estável: liso")),
      c("Onde ==limita==", "No Painel de Controle da NVIDIA, em Gerenciar configurações 3D, Taxa máxima de quadros.",
        passos("Painel NVIDIA", "Configurações 3D", "Taxa máxima de quadros")),
      c("E fica mais ==fria==", "Limita perto da taxa do seu monitor. A placa trabalha menos e esquenta menos.", {"tipo": "gpu", "uso": 70, "temp": 62}),
      dt("E o DT Boost, programa aqui do canal, acha o desempenho que o PC está perdendo e mede antes e depois.")])

# 26 ---------- Resizable BAR ----------
item("REBAR", so_dt("Na BIOS: Above 4G Decoding e Re-Size BAR Support ativados. Confere no Painel de Controle da NVIDIA > Informações do sistema."),
     leg("Resizable BAR: a opção da BIOS que deixa a placa de vídeo acessar toda a memória", "REBAR",
         ["Na BIOS: Above 4G Decoding e Re-Size BAR", "Precisa de placa-mãe e placa de vídeo compatíveis", "Confere no Painel de Controle da NVIDIA"],
         "nunca entrou na BIOS", "#resizablebar #bios #placadevideo #pcgamer #fps"),
     [c("A opção da ==BIOS== que pouca gente liga", "Tem uma opção na BIOS que muita gente nunca ligou.", chips("BIOS", "Desligada?")),
      c("Se chama ==Resizable BAR==", "Se chama Resizable BAR. Ela deixa o processador acessar a memória da placa de vídeo de uma vez.",
        {"tipo": "bios", "linhas": [["Above 4G Decoding", "Desativado", "Ativado"], ["Re-Size BAR Support", "Desativado", "Ativado"]], "aba": "Avançado"}),
      c("Onde ==confere==", "Depois, no Painel de Controle da NVIDIA, em Informações do sistema, confere se ficou ligado.",
        passos("Painel NVIDIA", "Informações do sistema", "Resizable BAR: Sim")),
      c("O ganho ==varia==", "O ganho muda de jogo pra jogo, e precisa de peças compatíveis.", chips("Depende do jogo", "Peças compatíveis")),
      dt("E o DT Boost, programa aqui do canal, mede o antes e depois pra você ver o que mudou no seu PC.")])

# 27 ---------- Gravar em segundo plano ----------
item("CAPTURA", so_dt("Caminho: Configurações > Jogos > Capturas > Gravar o que aconteceu."),
     leg("Seu Windows grava o jogo sem você saber: desligue Gravar o que aconteceu e ganhe desempenho", "CAPTURA",
         ["Configurações > Jogos > Capturas", "Gravar o que aconteceu fica gravando em segundo plano", "Não usa? Desliga"],
         "joga no PC fraco", "#windows11 #pcgamer #fps #pclento #dicasdepc"),
     [c("Seu Windows ==grava== o jogo?", "Seu Windows pode estar gravando o jogo o tempo todo, sem você saber.", chips("Gravando", "Sem você saber")),
      c("==Gravar o que aconteceu==", "A opção se chama Gravar o que aconteceu. Ela fica gravando em segundo plano.", {"tipo": "gpu", "uso": 85}),
      c("Onde ==desliga==", "Vai em Configurações, Jogos, Capturas, e desliga se você não usa.", passos("Configurações", "Jogos", "Capturas", "Desliga")),
      dt("E o DT Boost, programa aqui do canal, acha outros ajustes assim e corrige só o que você marcar.")])

# 28 ---------- Efeitos visuais ----------
item("EFEITOS", so_dt("Win + R > sysdm.cpl > Avançado > Desempenho > Configurações > Ajustar para obter um melhor desempenho."),
     leg("PC fraco mais rápido: desligue os efeitos visuais do Windows em 3 cliques", "EFEITOS",
         ["Win + R, digita sysdm.cpl", "Avançado > Desempenho > Configurações", "Ajustar para obter um melhor desempenho"],
         "tem PC ou notebook fraco", "#pcfraco #pclento #windows11 #windows10 #dicasdepc"),
     [c("PC fraco ==mais rápido==", "Tem PC fraco? Desliga a animação do Windows e ele responde mais rápido.", chips("PC fraco", "Mais rápido")),
      c("Abre o ==sysdm.cpl==", "Aperta Windows mais R e digita sysdm, ponto, cpl.", term("Win + R", "> sysdm.cpl", "Propriedades do Sistema")),
      c("Melhor ==desempenho==", "Vai em Avançado, Desempenho, Configurações, e marca Ajustar para obter um melhor desempenho.",
        passos("Avançado", "Desempenho", "Melhor desempenho")),
      c("A fonte ==bonita==", "Se a letra ficar feia, marca de volta só Suavizar bordas das fontes de tela.", chips("Suavizar fontes", "Marca de volta")),
      dt("O DT Boost, programa aqui do canal, é leve até em PC de quatro gigas e acha mais ajustes assim.")])

# 29 ---------- Reiniciar x desligar ----------
item("REINICIAR", so_dt("Pra ver há quanto tempo o PC não reinicia: Gerenciador de Tarefas > Desempenho > CPU > Tempo de atividade."),
     leg("Desligar não é reiniciar: por que o PC fica lento mesmo desligando todo dia", "REINICIAR",
         ["A Inicialização rápida faz o Desligar não zerar o sistema", "Gerenciador de Tarefas > Desempenho > CPU > Tempo de atividade", "Reiniciar zera de verdade"],
         "desliga o PC todo dia e acha que basta", "#windows11 #pclento #dicasdepc #windows10 #pc"),
     [c("Desligar ==não é== reiniciar", "Você desliga o PC todo dia e ele continua lento? Desligar não é reiniciar.", chips("Desligar", "Reiniciar")),
      c("A ==Inicialização rápida==", "Com a Inicialização rápida, o Windows guarda parte do sistema ao desligar. Não zera tudo.", passos("Desliga", "Guarda o sistema", "Volta igual")),
      c("Olha o ==tempo de atividade==", "No Gerenciador de Tarefas, em Desempenho, CPU, olha o tempo de atividade.",
        {"tipo": "gerenciador", "aba": "CPU", "total": "Uso 34%", "campos": [["Tempo de atividade", "12:07:31:15"], ["Processos", "286"]], "destaque": 0}),
      c("==Reinicia==", "Se tá em dias, reinicia. O reiniciar zera de verdade.", {"tipo": "flash"}),
      dt("E o DT Boost, programa aqui do canal, acha o que mais está deixando o PC lento e mede antes e depois.")])

# 30 ---------- Driver do chipset ----------
item("CHIPSET", so_dt("O driver do chipset fica no site da AMD, da Intel ou do fabricante da sua placa-mãe."),
     leg("Driver do chipset: o driver que todo mundo esquece depois de formatar o PC", "CHIPSET",
         ["O chipset controla USB, SSD e a comunicação das peças", "O Windows Update nem sempre instala o mais novo", "Baixa no site da AMD, Intel ou da placa-mãe"],
         "acabou de formatar o PC", "#driver #formatarpc #pcgamer #windows11 #dicasdepc"),
     [c("O driver que ==todo mundo esquece==", "Formatou o PC e instalou só o driver da placa de vídeo? Faltou um.", chips("Placa de vídeo: ok", "Chipset: ?")),
      c("Se chama ==chipset==", "É o driver do chipset. Ele cuida da comunicação das peças, do USB e do SSD.", chips("USB", "SSD", "Comunicação")),
      c("Onde ==baixa==", "O Windows Update nem sempre põe o mais novo. Baixa no site da AMD, da Intel ou da sua placa-mãe.",
        passos("Vê o modelo da placa-mãe", "Site do fabricante", "Instala o chipset")),
      dt("E o DT Boost, programa aqui do canal, acha o desempenho que o PC está perdendo depois de formatar.")])

assert len(L) == 30, len(L)

if __name__ == "__main__":
    p = Path(__file__).resolve().parent.parent / "reels.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    ids = {x["id"] for x in L}
    r = [x for x in r if x["id"] not in ids]
    # o lote entra antes dos pendentes antigos (assunto do momento envelhece); só posta depois de virar "pendente"
    i = next((k for k, x in enumerate(r) if x.get("status") == "pendente"), len(r))
    r = r[:i] + L + r[i:]
    p.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(L), "itens gravados como rascunho:", L[0]["id"], "a", L[-1]["id"])
