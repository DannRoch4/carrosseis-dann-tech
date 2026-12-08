# Imagens do YouTube no PC depois de cada post.
#   .\youtube-tarefa.ps1            cria (ou recria) a tarefa no Agendador do Windows
#   .\youtube-tarefa.ps1 -Rodar     o que a tarefa executa: git pull + python youtube.py
#   Remover: Unregister-ScheduledTask -TaskName 'Socialpost YouTube'
param([switch]$Rodar)
Set-Location $PSScriptRoot
$nome = 'Socialpost YouTube'

if ($Rodar) {
    New-Item -ItemType Directory -Force saida | Out-Null
    & {
        "--- $(Get-Date -Format 'dd/MM HH:mm')"
        git pull --ff-only --quiet
        python youtube.py --sem-abrir
        "saida: $LASTEXITCODE"
    } *>&1 | Out-File -Append -Encoding utf8 saida\youtube-tarefa.log
    exit $LASTEXITCODE
}

# Carrossel ter e qui às 15h; o segundo horário cobre post atrasado.
$gatilhos = @('15:20', '16:30', '18:00' | ForEach-Object { New-ScheduledTaskTrigger -Daily -At $_ })
$gatilhos += New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$acao = New-ScheduledTaskAction -Execute 'conhost.exe' -WorkingDirectory $PSScriptRoot `
    -Argument "--headless powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Rodar"
$opcoes = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 15)
Register-ScheduledTask -TaskName $nome -Action $acao -Trigger $gatilhos -Settings $opcoes -Force `
    -Description 'Baixa a fila e gera as imagens do post da Comunidade do YouTube.' | Out-Null
"Tarefa '$nome' criada."
