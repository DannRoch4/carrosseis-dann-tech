# Instala tudo que o projeto usa num PC Windows novo, sem admin (versões portáteis em E:\Ferramentas; sem disco E, em %LOCALAPPDATA%).
# Uso (PowerShell, na pasta do repo):  powershell -ExecutionPolicy Bypass -File .\setup-pc.ps1
# Depois: fechar e abrir o terminal, rodar `gh auth login --web`, `vercel login` e abrir o Claude Code aqui.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$L = if (Test-Path 'E:') { 'E:\Ferramentas' } else { $env:LOCALAPPDATA }
$bin = "$L\tools-portable\bin"
$nodeDir = "$L\node-portable\node-v22.11.0-win-x64"
$ghDir = "$L\gh-portable"
$tmp = Join-Path $env:TEMP 'setup-dann-tech'
New-Item -ItemType Directory -Force $bin, $tmp | Out-Null

function Get-Zip($url, $dest) {
    $z = Join-Path $tmp (Split-Path $url -Leaf)
    Write-Host "baixando $(Split-Path $url -Leaf)"
    Invoke-WebRequest $url -OutFile $z -UseBasicParsing
    Expand-Archive $z $dest -Force
}

# 1. uv (gerencia Python) + rtk (comprime saída do shell)
if (-not (Test-Path "$bin\uv.exe")) {
    Get-Zip 'https://github.com/astral-sh/uv/releases/download/0.13.10/uv-x86_64-pc-windows-msvc.zip' "$tmp\uv"
    Get-ChildItem "$tmp\uv" -Recurse -Filter *.exe | Copy-Item -Destination $bin -Force
}
if (-not (Test-Path "$bin\rtk.exe")) {
    Get-Zip 'https://github.com/rtk-ai/rtk/releases/download/v1.2.1/rtk-x86_64-pc-windows-msvc.zip' "$tmp\rtk"
    Get-ChildItem "$tmp\rtk" -Recurse -Filter rtk.exe | Copy-Item -Destination $bin -Force
}

# 2. Node portátil (node, npx, vercel, ccusage)
if (-not (Test-Path "$nodeDir\node.exe")) {
    Get-Zip 'https://nodejs.org/dist/v22.11.0/node-v22.11.0-win-x64.zip' "$L\node-portable"
}

# 3. GitHub CLI portátil
if (-not (Test-Path "$ghDir\bin\gh.exe")) {
    Get-Zip 'https://github.com/cli/cli/releases/download/v2.62.0/gh_2.62.0_windows_amd64.zip' $ghDir
}

# 4. PATH do usuário
$local = "$env:USERPROFILE\.local\bin"
$p = [Environment]::GetEnvironmentVariable('Path', 'User')
$add = @($bin, $local, "$ghDir\bin", $nodeDir) | Where-Object { $p -notlike "*$_*" }
if ($add) { [Environment]::SetEnvironmentVariable('Path', ($p.TrimEnd(';') + ';' + ($add -join ';')), 'User') }
$env:Path = "$bin;$local;$ghDir\bin;$nodeDir;$env:Path"

# 5. Python 3.12 + dependências do render + Chromium do Playwright
& "$bin\uv.exe" python install 3.12 --default
& "$bin\uv.exe" pip install --python python --system --break-system-packages -r requirements.txt
python -m playwright install chromium

# 6. graphify (mapa do código) + git hooks que atualizam o grafo a cada commit
& "$bin\uv.exe" tool install graphifyy
graphify hook install
graphify update .

# 6b. Headroom (comprime o contexto do Claude Code): só o CLI, sem proxy global.
#     Proxy fixo + ANTHROPIC_BASE_URL derrubava o Claude Code (ECONNREFUSED) quando caía.
#     Uso sob demanda: headroom wrap claude (proxy só daquela sessão).
& "$bin\uv.exe" tool install --python 3.13 "headroom-ai[all]"

# 7. ccusage + vercel (globais no node portátil)
& "$nodeDir\npm.cmd" install -g ccusage vercel

# 8. Plugin caveman (o .claude/settings.json do projeto já ativa; aqui só baixa)
if (Get-Command claude -ErrorAction SilentlyContinue) {
    claude plugin marketplace add JuliusBrussee/caveman
    claude plugin install caveman@caveman --scope project
} else {
    Write-Host 'Claude Code não encontrado: instale (https://claude.com/claude-code) e rode este script de novo.'
}

# 9. Statusline claude-usage-line em qualquer projeto (configuração do usuário)
$cl = "$env:USERPROFILE\.claude"
New-Item -ItemType Directory -Force $cl | Out-Null
& "$nodeDir\node.exe" -e "const fs=require('fs'),p=process.argv[1];let s={};try{s=JSON.parse(fs.readFileSync(p,'utf8'))}catch{};s.statusLine={type:'command',command:'npx -y claude-usage-line@2.1.0',padding:0};fs.writeFileSync(p,JSON.stringify(s,null,2)+'\n')" "$cl\settings.json"

Write-Host "`nPronto. Falta (precisa de login seu):"
Write-Host '  gh auth login --web'
Write-Host '  cd dm-bot; vercel login; vercel link --yes --project dann-tech-dm-bot'
Write-Host 'Feche e abra o terminal pra pegar o PATH novo.'
