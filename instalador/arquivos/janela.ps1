# O instalador delega as operações de arquivos do jogo a comum.ps1.
. (Join-Path $PSScriptRoot 'comum.ps1')
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'divine-ui.cs'))) -ReferencedAssemblies System.Windows.Forms,System.Drawing,Accessibility
[System.Windows.Forms.Application]::EnableVisualStyles()
if (-not $EDICOES.Count) {
    [void][System.Windows.Forms.MessageBox]::Show((T 'Extraia o ZIP inteiro antes de instalar.' 'Extract the full ZIP before installing.'), 'Divine Prisma')
    return
}
$NOME_PACK = 'Divine Prisma'
$P = [Divine.Pal]
$NOMES_EDICAO = @{
    'orquidea' = (T 'Orquídea' 'Orchid')
    'celestial' = (T 'Celestial' 'Celestial')
    'eclipse-celestial' = (T 'Eclipse Celestial' 'Celestial Eclipse')
    'lotus-ancestral' = (T 'Lótus Ancestral' 'Ancestral Lotus')
    'classico' = (T 'Clássico' 'Classic')
    'magia-espectral' = (T 'Magia espectral' 'Spectral Magic')
    'bronze-esmaltado' = (T 'Bronze esmaltado' 'Enamelled Bronze')
}
$NOMES_CONTORNO = [ordered]@{ normal = (T 'Normal' 'Normal'); branco = (T 'Contorno branco' 'White outline') }
$NOMES = [ordered]@{
    roxo = (T 'Roxo' 'Purple'); ciano = (T 'Ciano' 'Cyan'); dourado = (T 'Dourado' 'Gold'); prata = (T 'Prata' 'Silver'); perola = (T 'Pérola' 'Pearl')
    rosa = (T 'Rosa' 'Pink'); verde = (T 'Verde' 'Green'); vermelho = (T 'Vermelho' 'Red')
}
$AMOSTRAS = @{ roxo = '#AD86F8'; ciano = '#61D4ED'; dourado = '#EBC370'; prata = '#C8D3DF'; perola = '#FFF0D6'
              rosa = '#EF86BB'; verde = '#8CD28B'; vermelho = '#EF7A7A' }
$script:Edicao = $EDICAO_PADRAO
$script:Cor = if ($script:Edicao -eq 'classico') { 'dourado' } else { 'verde' }
$script:Contorno = 'normal'
$script:Tamanho = 48
$script:Ocupado = $false
$script:Resultado = ''
$script:JogoAberto = $null
$script:Registro = New-Object 'System.Collections.Generic.List[string]'

$fontes = New-Object Divine.InstallerFonts (Join-Path $PSScriptRoot 'fonts')
$F_TITULO = $fontes.Create(29, 700)
$F_EDICAO = $fontes.Create(25, 600)
$F_SECAO = $fontes.Create(15, 600)
$F_TXT = $fontes.Create(14, 400)
$F_BOTAO = $fontes.Create(14, 600)
$F_PEQUENA = $fontes.Create(13, 400)

function Get-Imagem([string]$path) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { return $null }
    $stream = New-Object System.IO.MemoryStream (, [IO.File]::ReadAllBytes($path))
    try {
        $image = [System.Drawing.Image]::FromStream($stream)
        try { return (New-Object System.Drawing.Bitmap $image) }
        finally { $image.Dispose() }
    } finally { $stream.Dispose() }
}
function Get-Png([string]$tipo, [string]$variante, [int]$tam, [string]$edicao = $script:Edicao) {
    Get-Imagem (Join-Path (Get-PackSource $edicao) "$tipo/gw2-$tipo-$variante-$tam.png")
}
function New-Label($parent, [string]$text, [int]$x, [int]$y, [int]$w, [int]$h, $tone = $P::Text, $font = $F_TXT) {
    $label = New-Object Divine.DvLabel
    $label.SetBounds($x, $y, $w, $h)
    $label.Text = $text; $label.ForeColor = $tone; $label.Font = $font
    $label.BackColor = $parent.BackColor
    $parent.Controls.Add($label)
    return $label
}
function New-Botao($parent, [string]$text, [int]$x, [int]$y, [int]$w, [int]$h, [string]$tipo = 'Secondary') {
    $button = New-Object Divine.DvButton
    $button.SetBounds($x, $y, $w, $h)
    $button.Text = $text; $button.Font = $F_BOTAO; $button.Kind = $tipo
    $parent.Controls.Add($button)
    return $button
}
function New-Escolha($parent, [string]$text, [string]$group, $value, [int]$x, [int]$y, [int]$w, [int]$h) {
    $option = New-Botao $parent $text $x $y $w $h 'Option'
    $option.Group = $group; $option.Tag = $value
    return $option
}
function Add-Divisor($parent, [int]$x, [int]$y, [int]$w) {
    $line = New-Object System.Windows.Forms.Panel
    $line.SetBounds($x, $y, $w, 1)
    $line.BackColor = $P::Line
    $parent.Controls.Add($line)
}

$W = 1008
$form = New-Object System.Windows.Forms.Form
$form.Text = (T 'Divine Prisma · Instalador' 'Divine Prisma · Installer')
$form.StartPosition = 'CenterScreen'; $form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false; $form.BackColor = $P::Bg; $form.Font = $F_TXT
$form.AutoScaleDimensions = New-Object System.Drawing.SizeF(96, 96)
$form.AutoScaleMode = 'Dpi'
$form.AutoScroll = $true
$form.ClientSize = New-Object System.Drawing.Size($W, 647)
$form.Add_HandleCreated({ [Divine.Gfx]::DarkTitleBar($this.Handle, $P::Bg) })
$logo = New-Object System.Windows.Forms.PictureBox
$logo.SetBounds(26, 16, 50, 50)
$logo.SizeMode = 'Zoom'
$logo.Image = Get-Imagem (Join-Path $PSScriptRoot 'emblema.png')
if ($logo.Image) { $form.Icon = [Divine.Gfx]::MakeIcon($logo.Image) }
$form.Controls.Add($logo)
$null = New-Label $form 'Divine Prisma' 89 13 540 39 $P::Text $F_TITULO
$null = New-Label $form (T 'Instalador de cursores para Guild Wars 2' 'Cursor installer for Guild Wars 2') 91 51 540 23 $P::Mute
Add-Divisor $form 28 85 952

$null = New-Label $form (T 'Edição' 'Edition') 28 104 300 23 $P::Text $F_SECAO
$botoesEdicao = @{}
$larguras = @{ 'classico' = 103; 'magia-espectral' = 140; 'bronze-esmaltado' = 159; 'orquidea' = 116
               'celestial' = 154; 'eclipse-celestial' = 186; 'lotus-ancestral' = 184 }
$coresOriginais = @{ 'orquidea' = 'rosa'; 'lotus-ancestral' = 'rosa'; 'celestial' = 'dourado'; 'eclipse-celestial' = 'dourado' }
$x = 28
$linha = 133
foreach ($ed in $EDICOES) {
    $width = $larguras[$ed]
    if ($x + $width -gt 564) { $x = 28; $linha += 41 }
    $card = New-Escolha $form $NOMES_EDICAO[$ed] 'edicao' $ed $x $linha $width 36
    $card.Font = $F_PEQUENA
    $corIcone = if ($coresOriginais[$ed]) { $coresOriginais[$ed] } else { 'verde' }
    $card.Picture = Get-Png 'seta' $corIcone 32 $ed
    $botoesEdicao[$ed] = $card
    $x += $width + 6
}
$null = New-Label $form (T 'Cor' 'Colour') 28 215 200 23 $P::Text $F_SECAO
$botoesCor = @{}
$x = 28
foreach ($c in $NOMES.Keys) {
    $option = New-Escolha $form $NOMES[$c] 'cor' $c $x 244 62 55
    $option.Font = $F_PEQUENA; $option.Swatch = [System.Drawing.ColorTranslator]::FromHtml($AMOSTRAS[$c])
    $botoesCor[$c] = $option
    $x += 67
}
$null = New-Label $form (T 'Aparência' 'Appearance') 28 321 228 23 $P::Text $F_SECAO
$null = New-Label $form (T 'Tamanho' 'Size') 296 321 260 23 $P::Text $F_SECAO
$botoesContorno = @{
    normal = (New-Escolha $form $NOMES_CONTORNO.normal 'contorno' 'normal' 28 350 81 40)
    branco = (New-Escolha $form $NOMES_CONTORNO.branco 'contorno' 'branco' 117 350 149 40)
}
$botoesTamanho = @{}
$x = 296
foreach ($t in $TAMANHOS) {
    $botoesTamanho[$t] = New-Escolha $form "$t px" 'tamanho' $t $x 350 49 40
    $botoesTamanho[$t].Font = $F_PEQUENA
    $x += 54
}
$tgAliado = New-Object Divine.DvToggle
$tgAliado.SetBounds(28, 407, 532, 32)
$tgAliado.Text = (T 'Manter a seta de aliado verde' 'Keep the ally pointer green')
$tgAliado.Font = $F_TXT; $tgAliado.AccessibleRole = 'CheckButton'
$form.Controls.Add($tgAliado)
Add-Divisor $form 28 455 536

$null = New-Label $form (T 'Pasta do Guild Wars 2' 'Guild Wars 2 folder') 28 468 330 23 $P::Text $F_SECAO
$campo = New-Object Divine.DvCard
$campo.SetBounds(28, 498, 406, 40)
$campo.Border = $P::LineStrong
$form.Controls.Add($campo)
$tbPasta = New-Object Divine.DvTextBox
$tbPasta.SetBounds(12, 11, 344, 22)
$tbPasta.BorderStyle = 'None'; $tbPasta.BackColor = $P::Surface; $tbPasta.ForeColor = $P::Text
$tbPasta.Font = $F_TXT; $tbPasta.AccessibleName = (T 'Caminho da pasta do jogo' 'Game folder path')
$campo.Controls.Add($tbPasta)
$btLista = New-Botao $campo ([string][char]0x25BE) 367 5 32 30 'Ghost'
$btLista.AccessibleName = (T 'Outras pastas encontradas' 'Other folders found')
$btLista.Visible = $false
$mnPastas = New-Object System.Windows.Forms.ContextMenuStrip
$mnPastas.BackColor = $P::Surface2; $mnPastas.ForeColor = $P::Text
$mnPastas.ShowImageMargin = $false; $mnPastas.Font = $F_TXT
$btLista.Add_Click({ $mnPastas.Show($campo, 0, $campo.Height + 2) })
$btProcurar = New-Botao $form (T 'Procurar…' 'Browse…') 444 498 120 40
$stPasta = New-Object Divine.DvStatus
$stPasta.SetBounds(28, 543, 536, 21)
$stPasta.Font = $F_PEQUENA; $stPasta.ForeColor = $P::Mute
$form.Controls.Add($stPasta)

$cardPreview = New-Object Divine.DvCard
$cardPreview.SetBounds(594, 104, 386, 460)
$cardPreview.Radius = 15
$form.Controls.Add($cardPreview)
$null = New-Label $cardPreview (T 'Prévia' 'Preview') 18 13 170 20 $P::Mute $F_PEQUENA
$lbEdicao = New-Label $cardPreview '' 18 36 352 34 $P::Text $F_EDICAO
$lbPrevia = New-Label $cardPreview '' 19 74 349 23 $P::Soft
$pvPrevia = New-Object Divine.DvPreview
$pvPrevia.SetBounds(18, 112, 350, 299)
$pvPrevia.Font = $F_PEQUENA
$pvPrevia.DarkLabel = (T 'Fundo escuro' 'Dark background')
$pvPrevia.LightLabel = (T 'Fundo claro' 'Light background')
$cardPreview.Controls.Add($pvPrevia)
$null = New-Label $cardPreview (T 'Seta mostrada em tamanho real' 'Pointer shown at actual size') 18 428 350 20 $P::Mute $F_PEQUENA

Add-Divisor $form 28 584 952
$lbResultado = New-Label $form '' 28 597 455 37 $P::Mute
$btRegistro = New-Botao $form (T 'Ver detalhes' 'View details') 511 595 124 42 'Ghost'
$btDesinstalar = New-Botao $form (T 'Desinstalar…' 'Uninstall…') 648 595 139 42
$btInstalar = New-Botao $form (T 'Instalar cursores' 'Install cursors') 800 595 180 42 'Primary'
$btInstalar.Enabled = $false; $btDesinstalar.Enabled = $false

$ROTULOS = [string[]]@((T 'Mão' 'Hand'), (T 'Reviver' 'Revive'), (T 'Aliado' 'Ally'), (T 'Inimigo' 'Enemy'))
function Update-Previa {
    $suffix = if ($script:Contorno -eq 'branco') { '-brilho' } else { '' }
    $t = $script:Tamanho; $color = $script:Cor
    $ally = if ($tgAliado.Checked) { 'verde' } else { $color }
    $small = [int][Math]::Min($t, 48)
    $examples = [System.Drawing.Image[]]@(
        (Get-Png 'mao-aberta' "$color$suffix" $small),
        (Get-Png 'reviver' "$color$suffix" $small),
        (Get-Png 'seta' "$ally$suffix" $small),
        (Get-Png 'seta' "vermelho$suffix" $small)
    )
    $pvPrevia.ShowCursors((Get-Png 'seta' "$color$suffix" $t), $examples, $ROTULOS)
    $lbEdicao.Text = $NOMES_EDICAO[$script:Edicao]
    $lbPrevia.Text = "$($NOMES[$color]) · $t px · $($NOMES_CONTORNO[$script:Contorno])"
    $pvPrevia.AccessibleName = "$(T 'Seta' 'Pointer') · $($lbPrevia.Text)"
}

foreach ($option in $botoesEdicao.Values) {
    $option.Add_CheckedChanged({ if ($this.Checked) { $script:Edicao = $this.Tag; Update-Previa } })
}
foreach ($option in $botoesCor.Values) {
    $option.Add_CheckedChanged({ if ($this.Checked) { $script:Cor = $this.Tag; Update-Previa } })
}
foreach ($option in $botoesContorno.Values) {
    $option.Add_CheckedChanged({ if ($this.Checked) { $script:Contorno = $this.Tag; Update-Previa } })
}
foreach ($option in $botoesTamanho.Values) {
    $option.Add_CheckedChanged({ if ($this.Checked) { $script:Tamanho = [int]$this.Tag; Update-Previa } })
}
$tgAliado.Add_CheckedChanged({ Update-Previa })

function Get-Pasta { $tbPasta.Text.Trim().Trim('"') }

function Set-Resultado([string]$text, [System.Drawing.Color]$tone) {
    $script:Resultado = $text
    $script:TomResultado = $tone
    $lbResultado.Text = $text; $lbResultado.ForeColor = $tone
}

function Update-Status {
    $dir = Get-Pasta
    $stPasta.Clear()
    if (-not (Test-GameDir $dir)) {
        if ($dir) { $stPasta.Add((T 'Selecione a pasta que contém Gw2-64.exe.' 'Select the folder containing Gw2-64.exe.'), $P::Gold) }
        else { $stPasta.Add((T 'Selecione a pasta que contém Gw2-64.exe.' 'Select the folder containing Gw2-64.exe.'), $P::Mute) }
        $btInstalar.Enabled = $false; $btDesinstalar.Enabled = $false
        $lbResultado.Text = ''
        return
    }
    $state = Get-GameStatus $dir
    if ($state.Nexus) { $stPasta.Add((T 'Nexus encontrado' 'Nexus found'), $P::Success) }
    else { $stPasta.Add((T 'Nexus não encontrado' 'Nexus not found'), $P::Gold) }
    if ($state.CustomCursors) { $stPasta.Add((T 'Custom Cursors encontrado' 'Custom Cursors found'), $P::Success) }
    else { $stPasta.Add((T 'Custom Cursors não encontrado' 'Custom Cursors not found'), $P::Gold) }
    $script:JogoAberto = Test-GameRunning
    $btInstalar.Enabled = -not ($script:JogoAberto -or $script:Ocupado)
    $btDesinstalar.Enabled = -not ($script:JogoAberto -or $script:Ocupado) -and ($state.Settings -or $state.Pack)
    if ($script:Ocupado) { return }
    if ($script:JogoAberto) {
        $lbResultado.Text = (T 'Feche o Guild Wars 2 para continuar.' 'Close Guild Wars 2 to continue.')
        $lbResultado.ForeColor = $P::GoldText
    } elseif (-not $state.CustomCursors -and -not $script:Resultado) {
        $lbResultado.Text = T 'No Nexus, abra Addons → Library e instale o Custom Cursors.' 'In Nexus, open Addons → Library and install Custom Cursors.'
        $lbResultado.ForeColor = $P::GoldText
    } elseif ($script:Resultado) {
        $lbResultado.Text = $script:Resultado
        $lbResultado.ForeColor = $script:TomResultado
    } else {
        $lbResultado.Text = if ($state.Pack) { T 'Divine Prisma instalado' 'Divine Prisma installed' } else { '' }
        $lbResultado.ForeColor = $P::Mute
    }
}

function Restore-Selection([string]$path) {
    if (-not (Test-GameDir $path)) { return }
    $settings = Get-SettingsPath $path
    if (-not (Test-Path -LiteralPath $settings)) { return }
    try { $cfg = Read-Settings $settings } catch { return }
    $cursors = @($cfg.cursors)
    foreach ($id in 3482162487, 2876413485, 180141693) {
        $entry = $cursors | Where-Object cursor_id -eq $id | Select-Object -First 1
        $file = "$($entry.file_path)" -replace '\\', '/'
        if ($file -notmatch '^addons/CustomCursors/cursors/([^/]+)/seta/gw2-seta-([a-z]+)(-brilho)?-(\d+)\.png$') { continue }
        $folder = if ($Matches[1] -eq 'gw2-facetado') { 'divine-prisma' } else { $Matches[1] }
        $edition = $EDICOES | Where-Object { $PACK_NAMES[$_] -eq $folder } | Select-Object -First 1
        $color = $Matches[2]; $size = [int]$Matches[4]
        $outline = if ($Matches[3]) { 'branco' } else { 'normal' }
        if (-not $edition -or -not $botoesCor[$color] -or -not $botoesTamanho[$size]) { continue }
        $botoesEdicao[$edition].Checked = $true
        $botoesCor[$color].Checked = $true
        $botoesTamanho[$size].Checked = $true
        $botoesContorno[$outline].Checked = $true
        $ally = $cursors | Where-Object cursor_id -eq 3067464994 | Select-Object -First 1
        $tgAliado.Checked = $color -ne 'verde' -and "$($ally.file_path)" -match 'gw2-seta-verde(-brilho)?-\d+\.png$'
        return
    }
}

$tbPasta.Add_TextChanged({ $script:Resultado = ''; Update-Status; Restore-Selection (Get-Pasta) })
$btProcurar.Add_Click({
    $picker = New-Object System.Windows.Forms.FolderBrowserDialog
    $picker.Description = (T 'Selecione a pasta que contém Gw2-64.exe.' 'Select the folder containing Gw2-64.exe.')
    $picker.ShowNewFolderButton = $false
    if (Test-GameDir (Get-Pasta)) { $picker.SelectedPath = Get-Pasta }
    try {
        if ($picker.ShowDialog($form) -eq 'OK') { $tbPasta.Text = $picker.SelectedPath }
    } finally { $picker.Dispose() }
})

$script:Saida = { param($text, $color) $script:Registro.Add([string]$text) }

function New-Dialog([string]$title) {
    $dialog = New-Object System.Windows.Forms.Form
    $dialog.Text = $title; $dialog.StartPosition = 'CenterParent'
    $dialog.FormBorderStyle = 'FixedDialog'
    $dialog.MaximizeBox = $false; $dialog.MinimizeBox = $false; $dialog.ShowInTaskbar = $false
    $dialog.BackColor = $P::Bg; $dialog.Font = $F_TXT
    $dialog.Add_HandleCreated({ [Divine.Gfx]::DarkTitleBar($this.Handle, $P::Bg) })
    return $dialog
}

function Show-Aviso([string]$title, [string]$body, [object[]]$buttons, [string]$tone = 'normal') {
    $dialog = New-Dialog $NOME_PACK
    try {
        $heading = if ($tone -eq 'erro') { $P::Danger } else { $P::Text }
        $null = New-Label $dialog $title 24 17 491 35 $heading $F_SECAO
        $label = New-Label $dialog $body 24 62 491 20 $P::Soft
        $label.Wrap = $true
        $label.Height = $label.HeightForWidth()
        $y = $label.Bottom + 22
        $x = 515
        for ($i = $buttons.Count - 1; $i -ge 0; $i--) {
            $button = $buttons[$i]
            $width = [int][Math]::Max(105, [System.Windows.Forms.TextRenderer]::MeasureText($button[1], $F_BOTAO).Width + 26)
            $x -= $width
            $control = New-Botao $dialog $button[1] $x $y $width 40 $button[2]
            $control.Tag = $button[0]
            $control.Add_Click({ $this.FindForm().Tag = $this.Tag; $this.FindForm().Close() })
            if ($button[0] -eq 'cancel') { $dialog.ActiveControl = $control }
            $x -= 8
        }
        $dialog.ClientSize = New-Object System.Drawing.Size(539, ($y + 60))
        [void]$dialog.ShowDialog($form)
        return $dialog.Tag
    } finally { $dialog.Dispose() }
}

$btRegistro.Add_Click({
    $dialog = New-Dialog (T 'Detalhes da instalação' 'Installation details')
    try {
        $dialog.ClientSize = New-Object System.Drawing.Size(590, 340)
        $log = New-Object Divine.DvTextBox
        $log.SetBounds(18, 18, 554, 304)
        $log.ReadOnly = $true; $log.Multiline = $true; $log.ScrollBars = 'Vertical'
        $log.BackColor = $P::Surface; $log.ForeColor = $P::Soft; $log.Font = $F_PEQUENA
        $log.AccessibleName = (T 'Registro da instalação' 'Installation log')
        $log.Text = if ($script:Registro.Count) { $script:Registro -join [Environment]::NewLine } else {
            T 'Nenhuma operação de instalação nesta sessão.' 'No installation activity in this session.'
        }
        $dialog.Controls.Add($log)
        [void]$dialog.ShowDialog($form)
    } finally { $dialog.Dispose() }
})

function Invoke-Seguro([string]$message, [scriptblock]$action) {
    if ($script:Ocupado) { return }
    $script:Ocupado = $true
    $script:Resultado = ''
    $form.UseWaitCursor = $true; $btInstalar.Enabled = $false; $btDesinstalar.Enabled = $false
    $lbResultado.Text = $message; $lbResultado.ForeColor = $P::Soft
    $form.Refresh()
    try { & $action }
    catch {
        Say $_.Exception.Message $_.Exception.Message 'Red'
        Set-Resultado (T 'A operação falhou. Veja os detalhes.' 'The operation failed. See details.') $P::Danger
        [void](Show-Aviso (T 'Falha na operação' 'Operation failed') $_.Exception.Message @(, @('ok', (T 'Fechar' 'Close'), 'Primary')) 'erro')
    }
    finally {
        $script:Ocupado = $false
        $form.UseWaitCursor = $false
        Update-Status
    }
}

$btInstalar.Add_Click({
    $dir = Get-Pasta
    $force = $false
    if (-not (Get-GameStatus $dir).CustomCursors) {
        $body = T 'Se o addon já está instalado pelo Nexus, você pode continuar. Caso contrário, instale o Custom Cursors pelo menu de addons do jogo.' 'Continue if you have already installed the addon through Nexus. Otherwise, install Custom Cursors through the in-game addons menu.'
        $actions = @(@('cancel', (T 'Cancelar' 'Cancel'), 'Ghost'), @('install', (T 'Continuar a instalação' 'Continue installing'), 'Primary'))
        $choice = Show-Aviso (T 'Custom Cursors não encontrado' 'Custom Cursors not found') $body $actions
        if ($choice -ne 'install') { return }
        $force = $true
    }
    Invoke-Seguro (T 'Instalando cursores…' 'Installing cursors…') {
        $null = Install-Pack $dir $script:Cor $script:Tamanho $tgAliado.Checked $force $script:Edicao $script:Contorno
        Set-Resultado (T 'Cursores instalados. Você já pode abrir o jogo.' 'Cursors installed. You can now start the game.') $P::Success
    }
})

$btDesinstalar.Add_Click({
    $body = T 'As edições do Divine Prisma serão desativadas. Você pode manter os arquivos de cursor ou apagar as pastas do pacote.' 'The Divine Prisma editions will be disabled. You can keep the cursor files or remove the pack folders.'
    $actions = @(@('cancel', (T 'Cancelar' 'Cancel'), 'Ghost'), @('keep', (T 'Manter arquivos' 'Keep files'), 'Secondary'),
        @('remove', (T 'Apagar arquivos' 'Remove files'), 'Secondary'))
    $choice = Show-Aviso (T 'Restaurar os cursores do jogo?' 'Restore the game cursors?') $body $actions
    if ($choice -notin @('keep', 'remove')) { return }
    Invoke-Seguro (T 'Restaurando cursores…' 'Restoring cursors…') {
        $null = Uninstall-Pack (Get-Pasta) ($choice -eq 'remove')
        Set-Resultado (T 'Os cursores do jogo foram restaurados.' 'Game cursors restored.') $P::Success
    }
})

$monitor = New-Object System.Windows.Forms.Timer
$monitor.Interval = 2500
$monitor.Add_Tick({
    if (-not $script:Ocupado -and (Test-GameDir (Get-Pasta)) -and (Test-GameRunning) -ne $script:JogoAberto) {
        Update-Status
    }
})
$form.Add_Shown({
    $area = [System.Windows.Forms.Screen]::FromControl($form).WorkingArea
    if ($form.Width -gt $area.Width -or $form.Height -gt $area.Height) {
        $form.Size = New-Object System.Drawing.Size(([Math]::Min($form.Width,$area.Width)), ([Math]::Min($form.Height,$area.Height)))
        $form.Location = $area.Location
    }
    if (-not (Get-Pasta)) {
        $stPasta.Clear()
        $stPasta.Add((T 'Procurando a pasta do jogo…' 'Looking for the game folder…'), $P::Mute)
        $form.Refresh()
    }
    try { $found = @(Get-GameDirCandidates) }
    catch { Say $_.Exception.Message $_.Exception.Message 'Yellow'; $found = @() }
    foreach ($dir in $found) {
        $item = $mnPastas.Items.Add($dir)
        $item.ForeColor = $P::Text
        $item.Add_Click({ $tbPasta.Text = $this.Text })
    }
    $btLista.Visible = $found.Count -gt 1
    if ($found.Count) {
        $tbPasta.Text = $found[0]
        Say "Pasta encontrada: $($found[0])" "Folder found: $($found[0])"
    } else { Update-Status }
    $monitor.Start()
})
$form.Add_FormClosed({
    $monitor.Stop(); $monitor.Dispose(); $mnPastas.Dispose()
    if ($logo.Image) { $logo.Image.Dispose() }
})

$botoesEdicao[$script:Edicao].Checked = $true
$botoesContorno[$script:Contorno].Checked = $true
$botoesCor[$script:Cor].Checked = $true
$botoesTamanho[$script:Tamanho].Checked = $true
Update-Status
[void]$form.ShowDialog()
$form.Dispose()
foreach ($font in $F_TITULO, $F_EDICAO, $F_SECAO, $F_TXT, $F_BOTAO, $F_PEQUENA) { $font.Dispose() }
$fontes.Dispose()
