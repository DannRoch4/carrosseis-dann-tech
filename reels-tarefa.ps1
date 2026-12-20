# Reels animados com a voz clonada do Dann, gerados no PC (GPU) depois de cada post.
#   .\reels-tarefa.ps1            cria (ou recria) a tarefa no Agendador do Windows
#   .\reels-tarefa.ps1 -Rodar     o que a tarefa executa: git pull + reels.py motion + push do reels.json
#   Remover: Unregister-ScheduledTask -TaskName 'Socialpost Reels'
# O Actions espera 6 h depois do post antes de gerar com edge-tts, então o PC ligado sempre ganha.
param([switch]$Rodar)
Set-Location $PSScriptRoot
$nome = 'Socialpost Reels'

if ($Rodar) {
    New-Item -ItemType Directory -Force saida | Out-Null
    & {
        "--- $(Get-Date -Format 'dd/MM HH:mm')"
        git pull --ff-only --quiet
        python reels.py motion 2
        "saida: $LASTEXITCODE"
        python site.py --deploy-se-mudou
        "site: $LASTEXITCODE"
        if (git status --porcelain reels.json) {
            git add reels.json
            git commit -m "reels: animado com voz clonada (PC)" --quiet
            git pull --rebase --quiet
            git push --quiet
            "push: $LASTEXITCODE"
        }
    } *>&1 | Out-File -Append -Encoding utf8 saida\reels-tarefa.log
    exit $LASTEXITCODE
}

# Posts às 07h, 12h e 21h; o segundo horário de cada um cobre post atrasado.
$gatilhos = @('07:40', '09:00', '12:40', '14:00', '21:40', '23:00' | ForEach-Object { New-ScheduledTaskTrigger -Daily -At $_ })
$gatilhos += New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$acao = New-ScheduledTaskAction -Execute 'conhost.exe' -WorkingDirectory $PSScriptRoot `
    -Argument "--headless powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Rodar"
$opcoes = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 60)
Register-ScheduledTask -TaskName $nome -Action $acao -Trigger $gatilhos -Settings $opcoes -Force `
    -Description 'Gera os Reels animados com a voz clonada (Qwen3-TTS) e sobe pra release reels.' | Out-Null
"Tarefa '$nome' criada."
