# Monta uma prancha em escala nativa usando os arquivos gerados pelo projeto.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$root = Split-Path $PSScriptRoot -Parent
$edicoes = [ordered]@{
    'classico'='Clássico'; 'magia-espectral'='Magia espectral'; 'bronze-esmaltado'='Bronze esmaltado'
    'orquidea'='Orquídea'; 'celestial'='Celestial'; 'eclipse-celestial'='Eclipse Celestial'; 'lotus-ancestral'='Lótus Ancestral'
}
$sheet = [Drawing.Bitmap]::new(1024,1010)
$g = [Drawing.Graphics]::FromImage($sheet)
$g.TextRenderingHint = 'AntiAliasGridFit'
function Paint-Box($x,$y,$width,$height,$color) {
    $brush = [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))
    $g.FillRectangle($brush,$x,$y,$width,$height)
    $brush.Dispose()
}
function Write-Label($label,$x,$y,$size,$color,$style='Regular') {
    $brush = [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))
    $font = [Drawing.Font]::new('Segoe UI',$size,[Drawing.FontStyle]$style,[Drawing.GraphicsUnit]::Pixel)
    $g.DrawString($label,$font,$brush,[float]$x,[float]$y)
    $font.Dispose()
    $brush.Dispose()
}
function Show-Icon($type,$color,$x,$size=96) {
    $im=[Drawing.Image]::FromFile("$root/pack/$slug/$type/gw2-$type-$color-$size.png")
    $g.DrawImageUnscaled($im,[int]($x-$size/2),[int]($y+58-$size/2))
    $im.Dispose()
}
Paint-Box 0 0 1024 1010 '#10131D'
Write-Label 'DIVINE   /   PRISMA' 28 21 15 '#DFBC88' Bold
Write-Label 'Pérola' 24 38 43 '#FFF3DA' Bold
Write-Label 'Prata à esquerda para comparar. Os demais cursores usam Pérola.' 29 99 18 '#C4CAD9'
foreach ($item in @(@('EDIÇÃO',28),@('PRATA',265),@('PÉROLA',397),@('MARTELO',517),@('REVIVER',657),@('SETA   /   48 PX',837))) {
    Write-Label $item[0] $item[1] 145 15 '#EBD3AD' Bold
}
$i = 0
foreach ($slug in $edicoes.Keys) {
    $y=174+$i*116
    Paint-Box 24 $y 976 113 '#1B2130'
    Paint-Box 242 $y 100 113 '#252D3E'
    Paint-Box 793 $y 99 113 '#0B0E18'
    Paint-Box 892 $y 108 113 '#E8E5DF'
    Write-Label $edicoes[$slug] 34 ($y+43) 20 '#F1F3F6' Bold
    Show-Icon seta prata 292
    Show-Icon seta perola 424
    Show-Icon martelo perola 554
    Show-Icon reviver perola 690
    Show-Icon seta perola 842 48
    Show-Icon seta perola 946 48
    $i++
}
$sheet.Save("$root/docs/previas/perola.png",[Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$sheet.Dispose()
