# Desenvolvimento do Divine Prisma

[Início](../README.md) · [Guia de arte](README.md) · [Interface](../DESIGN.md)

## Para quem quer mexer no código

No Windows, use Python 3.11 ou mais recente e execute `python -m pip install -r requirements.txt` na raiz do projeto. Os PNGs gerados ficam em `pack/`, fora do Git.

| Script | O que faz |
|---|---|
| `scripts/gw2_cursors.py pack/classico [--sheet previa.png] [--only tipos]` | Gera os PNGs, o `hotspots.json` e a prévia do Clássico. |
| `scripts/gw2_cursors_audit_halo.py <pack de uma edição> <saida.png>` | Mede a largura da borda de brilho. |
| `scripts/gw2_cursors_to_cur.py <pack de uma edição> <saida>` | Converte os PNGs em `.cur`, por cor e tamanho. |
| `scripts/gw2_cursors_check_cur.py <saida>` | Abre cada `.cur` pela API do Windows e confere o tamanho e o ponto de clique. |
| `scripts/gw2_cursors_build_kit.py` | Monta o instalador unificado, as prévias, os presets manuais, os ZIPs e os hashes. |

O instalador fica em `kit/_instalador`: `janela.ps1` (a janela), `divine-ui.cs` (os controles desenhados nas cores da DIVINE), `comum.ps1` (instalar e desinstalar), `instalar.ps1` e `desinstalar.ps1` (linha de comando) e `mapa.json` (id → desenho e modo de contraste).

### Montar a distribuição unificada

Para manter o desenho publicado do Clássico, extraia o [kit da versão 2.0.0](https://github.com/divinegw/divine-prisma/releases/download/v2.0.0/divine-prisma-kit.zip) em `referencia/`. O argumento `--base` reaproveita os PNGs e os pontos de clique e gera Pérola a partir do Prata. Sem esse argumento, o gerador desenha uma variante experimental com silhuetas diferentes.

Execute da raiz do projeto. A última etapa cria um ZIP independente por nova edição em `dist/edicoes/`, com instalador, configurações manuais e cursores para YoloMouse. Consulte as [fontes das quatro famílias](README.md).

```powershell
python scripts/gw2_cursors.py pack/classico --base "referencia/divine-prisma-kit/_arquivos/divine-prisma" --sheet pack/classico/_previa.png
python scripts/gw2_cursors_magia_espectral.py docs/edicoes/magia-espectral/mestres pack/magia-espectral
python scripts/gw2_cursors_bronze_esmaltado.py docs/edicoes/bronze-esmaltado/mestres pack/bronze-esmaltado
python scripts/gw2_cursors_familias.py
python scripts/gw2_cursors_to_cur.py pack/classico 'dist/divine-prisma-cur/Clássico'
python scripts/gw2_cursors_to_cur.py pack/magia-espectral 'dist/divine-prisma-cur/Magia espectral'
python scripts/gw2_cursors_to_cur.py pack/bronze-esmaltado 'dist/divine-prisma-cur/Bronze esmaltado'
python scripts/gw2_cursors_check_cur.py 'dist/divine-prisma-cur/Clássico'
python scripts/gw2_cursors_check_cur.py 'dist/divine-prisma-cur/Magia espectral'
python scripts/gw2_cursors_check_cur.py 'dist/divine-prisma-cur/Bronze esmaltado'
python scripts/gw2_cursors_to_cur.py pack/orquidea 'dist/divine-prisma-cur/Orquídea'
python scripts/gw2_cursors_check_cur.py 'dist/divine-prisma-cur/Orquídea'
python scripts/gw2_cursors_to_cur.py pack/celestial 'dist/divine-prisma-cur/Celestial'
python scripts/gw2_cursors_check_cur.py 'dist/divine-prisma-cur/Celestial'
python scripts/gw2_cursors_to_cur.py pack/eclipse-celestial 'dist/divine-prisma-cur/Eclipse Celestial'
python scripts/gw2_cursors_check_cur.py 'dist/divine-prisma-cur/Eclipse Celestial'
python scripts/gw2_cursors_to_cur.py pack/lotus-ancestral 'dist/divine-prisma-cur/Lótus Ancestral'
python scripts/gw2_cursors_check_cur.py 'dist/divine-prisma-cur/Lótus Ancestral'
python scripts/gw2_cursors_build_kit.py pack/classico kit dist --espectral-pack pack/magia-espectral --bronze-pack pack/bronze-esmaltado --familias pack
python scripts/gw2_cursors_edicoes.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/previa-perola.ps1
```

### Teste do instalador

O teste simula o jogo aberto e fechado. Execute `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/testar-instalador.ps1`. O teste cria uma pasta temporária dentro de `dist/` e simula instalação, troca de edição, backup e desinstalação. Também verifica a recusa de um JSON sem a lista de cursores. Não usa a pasta real do jogo.

Publique os dois ZIPs de `dist/`, os quatro de `dist/edicoes/` e o arquivo consolidado `dist/SHA256.txt` em uma release. Mantenha os binários gerados fora do Git.

## Quais cursores mudam

O Custom Cursors reconhece cada cursor por um id, que é um hash da imagem do cursor do jogo. São 49 ids:

| Cursor do jogo | Desenho | Desligar | Baixo | Alto |
|---|---|---|---|---|
| Seta padrão / sobre link do chat | seta | 2876413485, 2359510116 | 3482162487, 2154574276 | 180141693 |
| Inimigo | seta vermelha fixa | 2681826372 | 2692527230 | — |
| Aliado (NPC amigo) | seta, na cor ou verde | 1391593731 | 3067464994 | — |
| Conversar | fala | 204507100 | 2733722094 | — |
| Interagir (prata e dourada) | engrenagem | 1904910409, 3176363084 | 3611259902, 774285540 | — |
| Pegar | mão aberta | 3536603594, 3872050656 | 3667960659, 197794381, 199871974 | — |
| Agarrar / ajustar | mão fechada / ajuste | 2147607764 / 161721809 | — / 2748539150 | — |
| Reviver | reviver | 3588320565, 4085153991 | 323847572, 3319337567 | — |
| Mira | mira | 1020886200, 2123062382 | 1150024876 | — |
| Inspecionar | lupa | 1282737976, 3685266938 | 1012485662, 4091533056 | — |
| Kit de reciclagem: pode / não pode | craft-perto / craft-longe | 2115911978 / 3060132843 | 3926064249 / 3071360303 | — |
| Redimensionar ↔ | redim-h | 2449019715, 1887523809 | 611207192 | — |
| Redimensionar ↕ | redim-v | 622306980, 3711244257 | 2121197186 | — |
| Redimensionar ⤡ / ⤢ | redim-diag1 / diag2 | 2060294237, 2953070793 / 1577035093 | 3568600054 / 1431119650 | — |

O mapa completo, com uma nota para cada id, está em [`kit/_instalador/mapa.json`](../kit/_instalador/mapa.json).

Os desenhos que o jogo não usa (martelo, girar, alvo, alvo de área, mão de apontar) também vão para a pasta do pack, e dá para escolher cada um no menu do Custom Cursors, dentro do jogo. O jogo não tem cursor de martelo: o kit de reciclagem, inclusive os infinitos, usa a seta com setas circulares (craft-perto / craft-longe).

> De onde vêm os ids: os do modo Desligar estão na lista *Current Known IDs*, que clollipops publicou no Discord do Raidcore. Os dos modos Baixo e Alto saíram do cache do próprio addon (`addons\CustomCursors\appcache\previews.json`), que guarda a imagem original de cada cursor que o jogo mostrou. Se algum cursor não mudar, ou mudar para o desenho errado, abra uma [issue](https://github.com/divinegw/divine-prisma/issues) dizendo em que modo de contraste aconteceu.
