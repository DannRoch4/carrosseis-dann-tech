"""Lote de Reels com roteiro próprio, 01 a 07/12/2026 (N002 a N021). Grava no reels.json como rascunho.
Fatos: API do GitHub (estrelas, licença, descrição) em 01/12/2026, README dos projetos e o site do DT Boost."""
import json
from pathlib import Path

DT = {"url": "https://dtboost.pages.dev/", "botao": "Baixar DT Boost"}
CANAL = "Mais dicas de IA, Windows e PC no canal Dann Tech no YouTube."


def leg(l1, kw, itens, amigo, tags, premio="o link"):
    corpo = "\n".join(f"{i}. {x}" for i, x in enumerate(itens, 1))
    return (f"{l1} 👇\n\nComenta \"{kw}\" que eu te mando {premio} no direct.\n\n{corpo}\n\n"
            f"Salva pra não esquecer e compartilha com aquele amigo que {amigo}.\n\n{CANAL}\n\n{tags}")


def gh(repo, desc, est, chips):
    return {"tipo": "github", "repo": repo, "desc": desc, "estrelas": est, "chips": chips}


def chips(*itens):
    return {"tipo": "chips", "itens": list(itens)}


def passos(*itens):
    return {"tipo": "passos", "itens": list(itens)}


def foto(url):
    return {"tipo": "foto", "url": url}


def c(titulo, fala, visual):
    return {"titulo": titulo, "fala": fala, "visual": visual}


def cta(kw, premio="o link"):
    return c("Quer o ==link==?", f"Comenta {kw.lower()} que eu te mando {premio} no direct.", {"tipo": "cta", "premio": premio})


def item(id_, tema, kw, link_dm, legenda, cenas):
    for cena in cenas:  # pausa antes do nome da ferramenta (a voz corria no nome em inglês)
        cena["fala"] = cena["fala"].replace("Se chama ", "Se chama... ").replace("Usa o ", "Usa o... ")
    return {"id": id_, "status": "rascunho", "fonte": "roteiro", "video": f"roteiro-{id_}.mp4", "tema": tema,
            "palavra_chave": kw, "link_dm": link_dm, "legenda": legenda, "cenas": cenas + [cta(kw)]}


def link(url, texto="Pronto, aqui está 👇", botao="Abrir no GitHub", dt=False):
    if dt:
        return {"botoes": [{"url": url, "botao": botao}, DT], "texto": texto}
    return {"url": url, "botao": botao, "texto": texto}


def so_dt(texto):
    return {"botoes": [DT], "texto": texto}


def dt_cena(titulo, fala, *itens):
    return c(titulo, fala, chips(*itens))


L = [
    # ---------- 01/12 ----------
    item("N002", "verde", "XMP", so_dt("Pronto, aqui está 👇\n\nO DT Boost mostra se a sua memória tá rodando abaixo do que ela aguenta."),
         leg("Memória RAM lenta: seu PC pode estar usando a RAM abaixo da velocidade que você pagou", "XMP",
             ["Confere a velocidade em Gerenciador de Tarefas > Desempenho > Memória", "Liga o XMP (Intel) ou EXPO (AMD) na BIOS",
              "O DT Boost acha esse ganho escondido e mede antes e depois"], "montou o PC e nunca entrou na BIOS",
             "#memoriaram #xmp #pcgamer #windows11 #dicasdepc"),
         [c("Sua ==memória RAM== pode estar lenta", "Sua memória RAM pode estar rodando mais devagar do que você pagou.",
            {"tipo": "ram", "rotulo": "DDR4 3200", "de": 3200, "para": 2133}),
          c("Ela vem no ==modo padrão==", "Muita memória vem ligada numa velocidade padrão, mais baixa que a da caixa.", {"tipo": "bios", "linhas": [["Perfil de memória (XMP)", "Desativado", ""], ["Velocidade da DRAM", "2133", ""], ["Tensão da DRAM", "Auto", ""]]}),
          c("Confere em ==10 segundos==", "Abre o Gerenciador de Tarefas, vai em Desempenho, Memória, e olha a velocidade.",
            {"tipo": "gerenciador", "total": "16,0 GB", "campos": [["Em uso", "7,9 GB"], ["Velocidade", "2133 MT/s"], ["Slots usados", "2 de 4"], ["Formato", "DIMM"]], "destaque": 1}),
          c("Liga o ==XMP==", "Se tá abaixo, entra na BIOS e liga o XMP. Em placa AMD o nome pode ser EXPO.",
            {"tipo": "bios", "linhas": [["Perfil de memória (XMP)", "Desativado", "Perfil 1"], ["Velocidade da DRAM", "2133", "3200"], ["Tensão da DRAM", "Auto", "1.35V"]]}),
          dt_cena("O ==DT Boost== acha isso", "O DT Boost, programa aqui do canal, acha esse ganho escondido e mede o antes e depois. Tem versão grátis.",
                  "Ganho escondido", "Mede antes e depois", "Grátis")]),
    item("N003", "rosa", "ESPELHAR", link("https://github.com/Genymobile/scrcpy", "Pronto, aqui está 👇\n\nLiga a Depuração USB nas Opções do desenvolvedor antes."),
         leg("Espelhar celular Android no PC de graça: controla o celular pelo mouse e teclado com o scrcpy", "ESPELHAR",
             ["Mostra e controla o Android no PC, por cabo ou Wi-Fi", "Não instala nada no celular", "Código aberto no GitHub, mais de 150 mil estrelas"],
             "vive pegando o celular no meio do trabalho", "#android #espelhartela #scrcpy #dicasandroid #github"),
         [c("Seu ==Android== na tela do PC", "Dá pra usar o seu Android direto na tela do PC, com mouse e teclado.", {"tipo": "dispositivos", "rotulos": ["PC", "Android"], "sentido": "cel>pc", "espelho": True}),
          c("Se chama ==scrcpy==", "Se chama scrcpy. É grátis e tem mais de 150 mil estrelas no GitHub.",
            gh("scrcpy", "Mostra e controla o Android no PC", 156208, ["Código aberto", "Apache-2.0"])),
          c("Direto do ==GitHub==", "Você baixa direto do GitHub do projeto.", foto("https://github.com/Genymobile/scrcpy")),
          c("Como ==ligar==", "Liga a depuração USB nas opções do desenvolvedor, conecta o cabo e abre o scrcpy.",
            passos("Opções do desenvolvedor", "Depuração USB", "Conecta o cabo", "Abre o scrcpy")),
          c("Usa os ==apps do celular==", "Responde mensagem, usa app que não tem versão pra PC e grava a tela do celular.",
            chips("Apps do celular", "Copiar e colar", "Gravar a tela"))]),
    # ---------- 02/12 ----------
    item("N004", "creme", "SKILL", link("https://github.com/anthropics/skills", "Pronto, aqui está o repositório oficial 👇"),
         leg("Skills do Claude: o repositório oficial da Anthropic com habilidades prontas pra IA", "SKILL",
             ["Skills prontas: criar skill, PDF, Word, Excel, PowerPoint e design de site", "Repositório oficial da Anthropic, mais de 200 mil estrelas",
              "Cada skill é uma pasta com instruções que o Claude carrega quando precisa"], "usa IA todo dia",
             "#claude #claudecode #inteligenciaartificial #skills #ia"),
         [c("Seu ==Claude== pode aprender mais", "Seu Claude pode aprender a fazer coisa nova com uma skill.", chips("Skill = instrução pronta", "Ele usa quando precisa")),
          c("O ==repositório oficial==", "A própria Anthropic tem um repositório só de skills, com mais de 200 mil estrelas.",
            gh("anthropics/skills", "Repositório público de Agent Skills", 202836, ["Oficial", "Anthropic"])),
          c("O que ==vem nele==", "Tem skill pra criar skill, mexer em PDF, Word, Excel e PowerPoint, e uma de design de site.",
            chips("skill-creator", "pdf", "docx", "xlsx", "pptx", "frontend-design")),
          c("Uma pasta com ==instruções==", "Cada skill é uma pasta com instruções. O Claude só carrega quando a tarefa pede.",
            {"tipo": "terminal", "linhas": ["> skills/", "  pdf/SKILL.md", "  xlsx/SKILL.md", "  frontend-design/SKILL.md"]}),
          c("Esse perfil usa skill", "Esse perfil mesmo roda com skills: uma escreve o gancho, outra o roteiro.", {"tipo": "flash"})]),
    item("N005", "neon", "STUTTER", so_dt("Pronto, aqui está 👇\n\nNo DT Boost: caçador de microtravada e prova antes e depois."),
         leg("Jogo travando com FPS alto? Isso é stutter, e o FPS médio esconde", "STUTTER",
             ["FPS médio alto e 1% low baixo = engasgo", "Shader, VRAM cheia, programa em segundo plano e driver estão entre as causas",
              "O DT Boost mostra o driver que trava e analisa cada engasgo"], "reclama que o jogo engasga mesmo com PC bom",
             "#stutter #pcgamer #fps #jogotravando #windows11"),
         [c("==FPS alto== e o jogo engasgando?", "FPS alto e o jogo engasgando? Isso tem nome: stutter.", {"tipo": "fps", "media": "144", "low": "38", "picos": True}),
          c("O FPS médio ==esconde==", "O FPS médio esconde a travada. Quem denuncia é o 1% low, os piores quadros.", {"tipo": "contador", "valor": 38, "rotulo": "1% low, os piores quadros"}),
          c("As ==causas== mais comuns", "Shader compilando, memória de vídeo cheia, programa em segundo plano ou driver travando o sistema.",
            chips("Shader", "VRAM cheia", "Segundo plano", "Driver")),
          c("Driver que ==trava==", "Um driver lento segura o sistema por milissegundos. Já é o suficiente pro jogo e o áudio engasgarem.",
            {"tipo": "terminal", "linhas": ["> latência por driver", "rede.sys      2,41 ms", "video.sys     0,62 ms", "audio.sys     0,05 ms"]}),
          dt_cena("O ==DT Boost== caça isso", "O DT Boost, programa aqui do canal, tem um caçador de microtravada que mostra qual driver tá travando.",
                  "Caçador de microtravada", "Análise de cada engasgo", "Antes e depois")]),
    item("N006", "verde", "ENVIAR", link("https://github.com/localsend/localsend", "Pronto, aqui está 👇\n\nInstala no PC e no celular e deixa os dois no mesmo Wi-Fi."),
         leg("Passar arquivo do celular pro PC sem cabo e sem internet: o LocalSend é um AirDrop grátis", "ENVIAR",
             ["Manda foto, vídeo e arquivo pela rede de casa", "Windows, Android, iPhone, Mac e Linux", "Sem conta e sem nuvem, código aberto"],
             "ainda manda arquivo pro próprio WhatsApp", "#localsend #android #dicasdepc #transferirarquivos #github"),
         [c("Para de mandar arquivo pro ==próprio WhatsApp==", "Para de mandar arquivo pro seu próprio WhatsApp pra passar pro PC.", {"tipo": "dispositivos", "rotulos": ["PC", "Celular"], "sentido": "cel>pc"}),
          c("Se chama ==LocalSend==", "Usa o LocalSend. É tipo o AirDrop, só que grátis e pra tudo.",
            gh("LocalSend", "Alternativa ao AirDrop, código aberto", 101650, ["Apache-2.0", "Grátis"])),
          c("Funciona em ==tudo==", "Funciona em Windows, Android, iPhone, Mac e Linux.", chips("Windows", "Android", "iPhone", "Mac", "Linux")),
          c("Como ==usar==", "Instala nos dois, deixa no mesmo Wi-Fi, escolhe o arquivo e toca no aparelho.",
            passos("Instala nos dois", "Mesmo Wi-Fi", "Escolhe o arquivo", "Toca no aparelho")),
          c("Vai pela ==rede de casa==", "O arquivo vai direto pela sua rede, sem passar por servidor.", foto("https://github.com/localsend/localsend"))]),
    # ---------- 03/12 ----------
    item("N007", "rosa", "OLLAMA", link("https://github.com/ollama/ollama", "Pronto, aqui está 👇\n\nModelo pequeno roda em PC simples; os grandes pedem mais memória."),
         leg("IA no seu PC sem internet: o Ollama roda modelos como Qwen, Gemma e DeepSeek de graça", "OLLAMA",
             ["Roda IA no próprio PC, sem mandar nada pra nuvem", "Modelos abertos como Qwen, Gemma, DeepSeek e gpt-oss", "Código aberto, mais de 180 mil estrelas no GitHub"],
             "não quer colar documento no ChatGPT", "#ollama #iagratis #inteligenciaartificial #ialocal #github"),
         [c("==IA== rodando no seu PC", "Dá pra rodar uma IA tipo ChatGPT dentro do seu PC, sem internet.", chips("Grátis", "Offline", "Privado")),
          c("Se chama ==Ollama==", "Se chama Ollama e já passou de 180 mil estrelas no GitHub.",
            gh("ollama", "Roda modelos de IA no seu computador", 188655, ["MIT", "Windows, Mac, Linux"])),
          c("Os ==modelos==", "Ele roda modelos abertos como Qwen, Gemma, DeepSeek e gpt-oss.", chips("Qwen", "Gemma", "DeepSeek", "gpt-oss")),
          c("Um ==comando==", "Instala, abre o terminal e roda um comando com o nome do modelo.",
            {"tipo": "terminal", "linhas": ["> ollama run gemma3", ">>> me explica o que é VRAM", "VRAM é a memória da placa de vídeo..."]}),
          c("Seus dados ficam aqui", "Nada sai do seu PC. Serve pra resumir documento que você não quer mandar pra nuvem.", {"tipo": "flash"})]),
    item("N008", "neon", "DUAL", so_dt("Pronto, aqui está 👇\n\nO DT Boost mostra se a memória tá em canal único."),
         leg("Um pente de memória só deixa o PC mais lento: entenda o dual channel", "DUAL",
             ["Com 1 pente a memória trabalha em canal único", "2 pentes iguais nos slots certos ligam o dual channel", "O DT Boost detecta e mede o antes e depois"],
             "comprou PC gamer com um pente só", "#dualchannel #memoriaram #pcgamer #fps #dicasdepc"),
         [c("==Um pente== de memória só?", "Seu PC tem um pente de memória só? Ele pode estar perdendo desempenho.", {"tipo": "ram", "pentes": 1, "rotulo": "DDR4 16GB"}),
          c("Metade da ==estrada==", "Com um pente, a memória usa um canal só. Com dois iguais, abre o segundo canal.", {"tipo": "ram", "pentes": 2, "rotulo": "DDR4 8GB"}),
          c("Confere ==agora==", "No Gerenciador de Tarefas, em Memória, olha quantos slots estão usados.", {"tipo": "gerenciador", "total": "16,0 GB", "campos": [["Em uso", "6,1 GB"], ["Velocidade", "3200 MT/s"], ["Slots usados", "1 de 2"], ["Formato", "DIMM"]], "destaque": 2}),
          c("O ==slot certo==", "Coloca dois pentes iguais nos slots que o manual da placa indica.", chips("Pentes iguais", "Slots do manual")),
          dt_cena("O ==DT Boost== mostra", "O DT Boost, programa aqui do canal, mostra se a memória tá em canal único e mede o ganho depois da troca.",
                  "Ganho escondido", "Mede antes e depois", "Grátis")]),
    item("N009", "creme", "NITIDEZ", link("https://github.com/upscayl/upscayl"),
         leg("Melhorar foto borrada com IA de graça: o Upscayl aumenta a resolução no PC", "NITIDEZ",
             ["Aumenta a resolução de foto com IA", "Roda no PC: Windows, Mac e Linux", "Grátis e código aberto"],
             "tem foto antiga borrada da família", "#upscayl #iagratis #melhorarfoto #inteligenciaartificial #github"),
         [c("Foto ==borrada==? A IA resolve", "Tem foto borrada ou pequena? Uma IA grátis aumenta a resolução no seu PC.", chips("Foto pequena", "Mais resolução", "Grátis")),
          c("Se chama ==Upscayl==", "Se chama Upscayl, é código aberto e tem mais de 50 mil estrelas.",
            gh("Upscayl", "Aumenta a resolução de imagem com IA", 53465, ["AGPL-3.0", "Windows, Mac, Linux"])),
          c("Como ==usar==", "Abre o programa, escolhe a foto, escolhe o modelo e manda aumentar.", passos("Escolhe a foto", "Escolhe o modelo", "Manda aumentar", "Salva")),
          c("Roda no ==seu PC==", "Ele usa a sua placa de vídeo, então a foto não sai do PC.", foto("https://github.com/upscayl/upscayl"))]),
    # ---------- 04/12 ----------
    item("N010", "rosa", "PODER", link("https://github.com/obra/superpowers", "Pronto, aqui está 👇\n\nNo Claude Code ele está no marketplace oficial de plugins."),
         leg("Claude Code com superpoderes: o plugin que ensina a IA a planejar antes de programar", "PODER",
             ["Superpowers: método de desenvolvimento em forma de skills", "Mais de 330 mil estrelas no GitHub, licença MIT", "Está no marketplace oficial de plugins do Claude"],
             "programa com IA", "#claudecode #claude #inteligenciaartificial #programacao #github"),
         [c("O plugin de ==Claude Code== que bombou", "Esse plugin de Claude Code passou de 330 mil estrelas no GitHub.",
            gh("superpowers", "Framework de skills e método de desenvolvimento", 330870, ["MIT", "Claude Code"])),
          c("Ele ensina ==método==", "Ele ensina a IA a trabalhar com método: entender o pedido, planejar e só depois programar.",
            passos("Entende o pedido", "Escreve o plano", "Programa em partes", "Testa e revisa")),
          c("Feito de ==skills==", "Tudo isso vem em forma de skills, que o Claude carrega quando precisa.", foto("https://github.com/obra/superpowers")),
          c("Instala no ==marketplace==", "No Claude Code ele está no marketplace oficial de plugins.",
            {"tipo": "terminal", "linhas": ["> /plugin", "Marketplace oficial", "superpowers   instalar"]})]),
    item("N011", "verde", "SUNSHINE", link("https://github.com/LizardByte/Sunshine", "Pronto, aqui está 👇\n\nNo celular, instala o Moonlight pra conectar.", "Abrir o Sunshine", dt=True),
         leg("Jogar jogo do PC no celular: o Sunshine transmite o seu PC pro celular ou TV pela rede", "SUNSHINE",
             ["Sunshine no PC, Moonlight no celular ou TV", "Funciona com placa NVIDIA, AMD e Intel", "Grátis e código aberto"],
             "queria jogar o jogo do PC deitado na cama", "#pcgamer #jogarnocelular #sunshine #moonlight #github"),
         [c("Jogo do ==PC no celular==", "Dá pra jogar o jogo do seu PC no celular ou na TV, pela rede de casa.", {"tipo": "dispositivos", "rotulos": ["PC", "Celular"], "sentido": "pc>cel", "espelho": True}),
          c("==Sunshine== e Moonlight", "No PC você instala o Sunshine. No celular, o Moonlight.",
            gh("Sunshine", "Servidor de streaming de jogos pro Moonlight", 44145, ["GPL-3.0", "Grátis"])),
          c("Qualquer ==placa==", "Funciona com placa NVIDIA, AMD e Intel.", {"tipo": "gpu"}),
          c("Como ==ligar==", "Instala o Sunshine, cria a senha, abre o Moonlight no celular e pareia com o PIN.",
            passos("Instala o Sunshine", "Cria a senha", "Abre o Moonlight", "Pareia com o PIN")),
          dt_cena("PC ==rendendo mais==", "E pro PC render mais no jogo, o DT Boost, programa aqui do canal, acha o desempenho perdido e mede antes e depois.",
                  "Ganho escondido", "Perfil por jogo", "Grátis")]),
    item("N012", "neon", "QUICKLOOK", link("https://github.com/QL-Win/QuickLook", dt=True),
         leg("Truque do Mac no Windows: aperta espaço e vê qualquer arquivo sem abrir, com o QuickLook", "QUICKLOOK",
             ["Seleciona o arquivo e aperta espaço", "Foto, vídeo, PDF e texto na hora", "Grátis e código aberto"], "abre arquivo por arquivo pra achar o certo",
             "#windows11 #quicklook #dicasdewindows #produtividade #github"),
         [c("==Espaço== e você vê o arquivo", "No Mac você aperta espaço e vê o arquivo sem abrir. No Windows também dá.", chips("Seleciona", "Aperta espaço", "Pronto")),
          c("Se chama ==QuickLook==", "Se chama QuickLook, é grátis e tem mais de 25 mil estrelas no GitHub.",
            gh("QuickLook", "O Quick Look do Mac no Windows", 25974, ["GPL-3.0", "Grátis"])),
          c("Abre ==de tudo==", "Mostra foto, vídeo, PDF e texto na hora, direto no Explorador.", chips("Foto", "Vídeo", "PDF", "Texto")),
          c("Direto do ==GitHub==", "Baixa no GitHub do projeto, instala e pronto.", foto("https://github.com/QL-Win/QuickLook"))]),
    # ---------- 05/12 ----------
    item("N013", "creme", "CHATLOCAL", link("https://github.com/open-webui/open-webui", "Pronto, aqui está 👇\n\nCombina com o Ollama pra rodar tudo no PC."),
         leg("ChatGPT no seu PC: o Open WebUI dá uma tela de chat pra IA que roda local", "CHATLOCAL",
             ["Tela de chat parecida com a do ChatGPT", "Funciona com o Ollama e com APIs compatíveis", "Mais de 150 mil estrelas no GitHub"],
             "quer IA sem mandar dado pra nuvem", "#openwebui #ialocal #ollama #inteligenciaartificial #github"),
         [c("Um ==ChatGPT== só seu", "Quer uma tela igual a do ChatGPT, mas com a IA rodando no seu PC?", chips("Tela de chat", "No seu PC")),
          c("Se chama ==Open WebUI==", "Se chama Open WebUI e passou de 150 mil estrelas no GitHub.",
            gh("open-webui", "Interface de IA fácil de usar", 159909, ["Ollama", "Grátis"])),
          c("Junta com o ==Ollama==", "Você liga ele no Ollama e conversa com o modelo que tá no seu computador.", foto("https://github.com/open-webui/open-webui")),
          c("O que ==dá pra fazer==", "Conversa, manda arquivo e guarda o histórico, tudo no seu PC.", chips("Conversa", "Arquivos", "Histórico"))]),
    item("N014", "verde", "LAUDO", so_dt("Pronto, aqui está 👇\n\nA saúde do PC é grátis; o laudo em PDF é do Pro."),
         leg("Comprar PC usado sem cair em cilada: o que conferir antes de pagar", "LAUDO",
             ["Saúde e vida útil do SSD", "Peças iguais às do anúncio", "Temperatura em uso", "O DT Boost gera laudo de PC usado em PDF"],
             "vai comprar PC usado no Marketplace", "#pcusado #pcgamer #dicasdepc #ssd #windows11"),
         [c("Vai comprar ==PC usado==?", "Vai comprar PC usado? Confere isso antes de pagar.", chips("SSD", "Peças", "Temperatura")),
          c("Confere o ==SSD==", "Olha a saúde e quanto o SSD já foi usado. SSD gasto é dor de cabeça.", {"tipo": "ssd", "saude": 92}),
          c("As peças ==batem==?", "Confere se processador, placa de vídeo e memória batem com o anúncio.",
            passos("Processador", "Placa de vídeo", "Memória", "Armazenamento")),
          c("Testa ==esquentando==", "Roda um jogo pesado por uns minutos e vê se a temperatura fica sob controle.", {"tipo": "gpu", "temp": 72}),
          dt_cena("O ==DT Boost== faz o laudo", "O DT Boost, programa aqui do canal, mostra a saúde do PC de graça e gera um laudo de PC usado em PDF.",
                  "Saúde do PC", "Vida do SSD", "Laudo em PDF")]),
    item("N015", "rosa", "TRANSCREVER", link("https://github.com/chidiwilliams/buzz"),
         leg("Transcrever áudio em texto de graça e sem internet: o Buzz usa o Whisper no seu PC", "TRANSCREVER",
             ["Transforma áudio e vídeo em texto", "Traduz e gera legenda", "Roda offline no PC, código aberto"],
             "transcreve aula ou reunião na mão", "#transcrever #whisper #iagratis #legendas #github"),
         [c("==Áudio vira texto== sem internet", "Transforma áudio e vídeo em texto, sem internet e de graça.", chips("Aula", "Reunião", "Vídeo")),
          c("Se chama ==Buzz==", "Se chama Buzz. Ele usa o Whisper, a IA de transcrição, dentro do seu PC.",
            gh("Buzz", "Transcreve e traduz áudio offline", 23204, ["MIT", "Whisper"])),
          c("Legenda ==pronta==", "Além do texto, ele traduz e gera arquivo de legenda pro seu vídeo.",
            {"tipo": "terminal", "linhas": ["> aula.mp3", "00:00:01 Hoje a gente vai falar de...", "00:00:04 ...memória RAM e SSD."]}),
          c("Direto do ==GitHub==", "Baixa no GitHub do projeto, arrasta o arquivo e espera.", foto("https://github.com/chidiwilliams/buzz"))]),
    # ---------- 06/12 ----------
    item("N016", "neon", "CLAUDE", link("https://github.com/anthropics/claude-code"),
         leg("Claude Code: a IA que trabalha dentro do seu PC e automatiza até um perfil do Instagram", "CLAUDE",
             ["Agente de IA que roda no terminal", "Lê seus arquivos, edita e roda comandos", "Mais de 150 mil estrelas no GitHub"],
             "quer automatizar tarefa chata", "#claudecode #claude #inteligenciaartificial #automacao #ia"),
         [c("Uma ==IA== que mexe no seu PC", "Essa IA não só conversa: ela mexe nos seus arquivos e roda comando no seu PC.", chips("Lê arquivos", "Edita", "Roda comandos")),
          c("Se chama ==Claude Code==", "Se chama Claude Code e o repositório passou de 150 mil estrelas.",
            gh("claude-code", "Programação com IA no terminal", 157650, ["Anthropic", "Terminal"])),
          c("Você ==pede==, ela faz", "Você pede em português e ela planeja, escreve o código e testa.",
            {"tipo": "terminal", "linhas": ["> cria um carrossel sobre PC lento", "Lendo fila.json...", "Gerando os slides...", "Pronto: saida/003/"]}),
          c("Esse perfil roda nela", "Esse perfil mesmo roda nela: os posts, os vídeos e as respostas no direct.", {"tipo": "flash"})]),
    item("N017", "verde", "PLAYNITE", link("https://github.com/JosefNemec/Playnite", botao="Abrir o Playnite", dt=True),
         leg("Todos os seus jogos do PC num lugar só: Steam, Epic e GOG juntos no Playnite", "PLAYNITE",
             ["Junta Steam, Epic, GOG e outras lojas", "Abre emulador também", "Grátis e código aberto"], "tem jogo espalhado em vários launchers",
             "#pcgamer #playnite #steam #epicgames #github"),
         [c("Jogo espalhado em ==vários launchers==?", "Tem jogo na Steam, na Epic, na GOG e não lembra onde?", chips("Steam", "Epic", "GOG", "Xbox")),
          c("Se chama ==Playnite==", "O Playnite junta tudo numa biblioteca só. Grátis e código aberto.",
            gh("Playnite", "Biblioteca de jogos de várias lojas", 14645, ["MIT", "Grátis"])),
          c("Até ==emulador==", "Ele também abre jogo de emulador, na mesma biblioteca.", foto("https://github.com/JosefNemec/Playnite")),
          dt_cena("E o PC ==rendendo mais==", "E pra cada jogo render mais, o DT Boost, programa aqui do canal, cria perfil por jogo e mede antes e depois.",
                  "Perfil por jogo", "Antes e depois", "Grátis")]),
    item("N018", "creme", "REMOTO", link("https://github.com/rustdesk/rustdesk", "Pronto, aqui está 👇\n\nSó aceite conexão de quem você conhece."),
         leg("Acessar o PC de longe de graça: o RustDesk é uma alternativa ao TeamViewer", "REMOTO",
             ["Controla outro PC pelo computador ou celular", "Código aberto, mais de 130 mil estrelas", "Dá pra usar servidor próprio"],
             "vive arrumando o PC da família por telefone", "#acessoremoto #rustdesk #teamviewer #dicasdepc #github"),
         [c("Arruma o PC da família ==de longe==", "Dá pra arrumar o PC da família de longe, de graça.", chips("Do PC", "Do celular", "Grátis")),
          c("Se chama ==RustDesk==", "Se chama RustDesk. É uma alternativa ao TeamViewer, de código aberto.",
            gh("RustDesk", "Acesso remoto, alternativa ao TeamViewer", 132260, ["AGPL-3.0", "Grátis"])),
          c("Como ==conectar==", "Instala nos dois, a pessoa te passa o ID e a senha, e você conecta.", passos("Instala nos dois", "Pega o ID", "Pega a senha", "Conecta")),
          c("Nunca passa o ID pra estranho", "Cuidado: nunca passa o seu ID pra estranho. Golpe usa acesso remoto.", {"tipo": "flash"})]),
    # ---------- 07/12 ----------
    item("N019", "rosa", "N8N", link("https://github.com/n8n-io/n8n"),
         leg("Automação com IA de graça: o n8n liga seus apps e faz a tarefa repetida sozinho", "N8N",
             ["Monta o fluxo arrastando blocos", "IA no meio do fluxo", "Dá pra rodar no seu PC ou servidor"],
             "perde tempo copiando dado de um app pro outro", "#n8n #automacao #inteligenciaartificial #produtividade #github"),
         [c("Tarefa repetida? ==Automatiza==", "Toda tarefa que você repete no computador dá pra automatizar.", chips("E-mail", "Planilha", "Mensagem")),
          c("Se chama ==n8n==", "O n8n passou de 200 mil estrelas no GitHub.", gh("n8n", "Automação de fluxos com IA", 212631, ["Fair-code", "Self-host"])),
          c("Arrasta os ==blocos==", "Você liga os apps arrastando blocos e coloca uma IA no meio pra decidir.",
            passos("Chegou e-mail", "IA resume", "Salva na planilha", "Te avisa")),
          c("Roda no ==seu PC==", "Dá pra rodar no seu próprio computador ou servidor.", foto("https://github.com/n8n-io/n8n"))]),
    item("N020", "neon", "GARGALO", so_dt("Pronto, aqui está 👇\n\nO teste de gargalo é grátis no DT Boost."),
         leg("Gargalo no PC gamer: como saber se o processador segura a placa de vídeo", "GARGALO",
             ["Placa bem abaixo de 100% de uso no jogo: o processador pode estar segurando", "Processador no limite e placa folgada = gargalo de CPU",
              "O DT Boost testa o gargalo de graça"], "vai trocar a placa de vídeo", "#gargalo #pcgamer #placadevideo #fps #dicasdepc"),
         [c("Placa nova e ==FPS igual==?", "Trocou a placa de vídeo e o FPS quase não mudou? Pode ser gargalo.", chips("Placa nova", "FPS igual")),
          c("O que é ==gargalo==", "Gargalo é quando uma peça segura a outra. A placa fica esperando o processador.", {"tipo": "gargalo", "cpu": 100, "gpu": 61}),
          c("Como ==ver==", "No jogo, se a placa fica bem abaixo de 100% de uso, o processador pode estar segurando.",
            {"tipo": "gpu", "uso": 61}),
          dt_cena("O ==DT Boost== testa", "O DT Boost, programa aqui do canal, testa o gargalo de graça e mede o desempenho antes e depois.",
                  "Teste de gargalo", "Benchmark", "Grátis")]),
    item("N021", "verde", "GALERIA", link("https://github.com/immich-app/immich", "Pronto, aqui está 👇\n\nPrecisa de um PC ou servidor ligado pra guardar as fotos."),
         leg("Sair do Google Fotos sem perder nada: o Immich guarda suas fotos no seu próprio PC", "GALERIA",
             ["Backup automático do celular pro seu PC", "App pra Android e iPhone", "Código aberto, mais de 120 mil estrelas"],
             "vive com o armazenamento do Google cheio", "#googlefotos #backup #immich #android #github"),
         [c("==Google Fotos== cheio?", "Armazenamento do Google cheio? Dá pra guardar as fotos no seu próprio PC.", chips("Sem mensalidade", "No seu PC")),
          c("Se chama ==Immich==", "Se chama Immich e tem mais de 120 mil estrelas no GitHub.",
            gh("Immich", "Fotos e vídeos no seu próprio servidor", 120560, ["AGPL-3.0", "Android e iPhone"])),
          c("Backup ==automático==", "O app no celular manda as fotos sozinho pro seu PC ou servidor.", foto("https://github.com/immich-app/immich")),
          c("O que ==precisa==", "Precisa de um computador ligado pra guardar as fotos e um pouco de configuração.",
            passos("PC ou servidor", "Instala o Immich", "App no celular", "Liga o backup"))]),
]

if __name__ == "__main__":
    p = Path(__file__).resolve().parent.parent / "reels.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    ids = {x["id"] for x in L}
    r = [x for x in r if x["id"] not in ids] + L
    p.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(L), "itens gravados como rascunho")
