# Executar após montar o kit, com Windows PowerShell 5.1.
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\dist\divine-prisma-kit\_arquivos\instalador\comum.ps1"
if ($EDICOES.Count -ne 7) { throw 'Kit incompleto' }
$base = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\dist'))
$game = Join-Path $base ("teste-" + [guid]::NewGuid().ToString('N'))
$null = New-Item -ItemType Directory -Path "$game\addons"
try {
    $null = New-Item -ItemType File -Path "$game\Gw2-64.exe","$game\addons\Custom_Cursors.dll"
    $settings = Get-SettingsPath $game
    # Simula os dois estados apenas no processo deste teste e na pasta fictícia.
    function Test-GameRunning { return $script:simuladoAberto }
    $script:simuladoAberto = $true
    $blocked = $false
    try { $null = Install-Pack $game perola 48 $false $false classico normal }
    catch { $blocked = $_.Exception.Message -match 'Guild Wars 2' }
    if (-not $blocked -or (Test-Path -LiteralPath $settings)) { throw 'Jogo aberto' }
    $script:simuladoAberto = $false
    foreach ($ed in $EDICOES) {
        $null = Install-Pack $game perola 48 $true $false $ed branco
        $cfg = Read-Settings $settings
        if ($cfg.cursors.Count -ne 49) { throw "IDs: $ed" }
        if (-not ($cfg.cursors.file_path -match 'gw2-seta-perola-brilho-48.png')) { throw "Pérola: $ed" }
        foreach ($entry in $cfg.cursors) {
            if (-not [IO.File]::Exists((Join-Path $game $entry.file_path))) { throw $entry.file_path }
        }
        if ($ed -ne $EDICOES[0] -and -not $cfg.general.enable_combat_cursor) { throw 'Preferência perdida' }
        $cfg.general.enable_combat_cursor = $true
        $cfg | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $settings -Encoding UTF8
    }
    if (@(Get-ChildItem "$settings.backup-*").Count -ne 6) { throw 'Backups' }
    if ((Uninstall-Pack $game $false) -ne 49) { throw 'Desinstalação' }
    if (@((Read-Settings $settings).cursors | Where-Object file_path).Count) { throw 'Mapeamento residual' }
    Set-Content -LiteralPath $settings -Value '{}' -Encoding ASCII
    $blocked = $false
    try { $null = Install-Pack $game verde 64 $false $false classico normal } catch { $blocked = $true }
    if (-not $blocked -or (Get-Content -LiteralPath $settings) -ne '{}') { throw 'Configuração inválida sobrescrita' }
    'OK: sete edições, troca, backups, preferências, remoção e configuração inválida.'
} finally {
    if ((Split-Path $game -Parent) -eq $base -and (Split-Path $game -Leaf) -match '^teste-[a-f0-9]{32}$') {
        Remove-Item -LiteralPath $game -Recurse -Force
    }
}
