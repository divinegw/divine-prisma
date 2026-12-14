# Divine Prisma

Cursores para **Guild Wars 2 no Windows**, criados pela guilda DIVINE. Escolha uma das sete edições e ajuste o tamanho, a cor e o contorno para encontrar a seta no meio da luta.

**[Baixar o instalador para Nexus](https://github.com/divinegw/divine-prisma/releases/latest/download/divine-prisma-kit.zip)** · [Baixar cursores para YoloMouse](https://github.com/divinegw/divine-prisma/releases/latest/download/divine-prisma-cur.zip) · [Todos os downloads](https://github.com/divinegw/divine-prisma/releases/latest) · [English](#english)

| Clássico | Magia espectral | Bronze esmaltado | Orquídea | Celestial | Eclipse Celestial | Lótus Ancestral |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| [![classico](docs/previas/setas/classico.png)](docs/previas/classico/previa.png) | [![magia-espectral](docs/previas/setas/magia-espectral.png)](docs/previas/magia-espectral.png) | [![bronze-esmaltado](docs/previas/setas/bronze-esmaltado.png)](docs/previas/bronze-esmaltado.png) | [![orquidea](docs/previas/setas/orquidea.png)](docs/previas/orquidea.png) | [![celestial](docs/previas/setas/celestial.png)](docs/previas/celestial.png) | [![eclipse-celestial](docs/previas/setas/eclipse-celestial.png)](docs/previas/eclipse-celestial.png) | [![lotus-ancestral](docs/previas/setas/lotus-ancestral.png)](docs/previas/lotus-ancestral.png) |

Clique em uma seta para ver a edição completa. Cada uma inclui **20 desenhos**, oito cores, cinco tamanhos de 32 a 128 px e duas aparências, Normal e Contorno branco.

## Pérola nas sete edições · v2.1.0

**Pérola** é a oitava cor. O Clássico ganhou reflexos de marfim, a Orquídea tem pétalas rosadas e o Eclipse Celestial combina branco com sombras lilases. **Prata** continua disponível com seus tons frios.

Já usa o Divine Prisma? Feche o jogo, extraia o [kit atualizado](https://github.com/divinegw/divine-prisma/releases/latest/download/divine-prisma-kit.zip) em uma pasta nova e abra `Instalar.bat`. Selecione sua edição, escolha **Cor → Pérola** e clique em **Instalar cursores**. Você pode atualizar sem desinstalar a versão anterior.

<details>
<summary>Comparar Prata e Pérola nas sete edições</summary>

A primeira seta de cada linha é Prata. Os demais exemplos mostram Pérola, incluindo a seta em 48 px sobre fundos escuro e claro.

![Comparação das setas Prata e Pérola, martelo e reviver nas sete edições](docs/previas/perola.png)

[Ver os 20 desenhos do Clássico em Pérola](docs/previas/classico/previa-perola.png)

</details>

## Instalar com Nexus

1. Instale o [Nexus](https://raidcore.gg/Nexus). No jogo, pressione **Ctrl+O** e abra **Addons → Library → Custom Cursors → Install**. Feche o Guild Wars 2.
2. Baixe [divine-prisma-kit.zip](https://github.com/divinegw/divine-prisma/releases/latest/download/divine-prisma-kit.zip). No Windows, clique com o botão direito e selecione **Extrair tudo**. Use uma pasta nova a cada atualização.
3. Abra **`Instalar.bat`** dentro da pasta extraída. Mantenha a pasta `_arquivos` ao lado dele.
4. Confira a pasta do jogo. Se a detecção falhar, clique em **Procurar…** e selecione a pasta que contém `Gw2-64.exe`.
5. Escolha edição, cor, aparência e tamanho. Clique em **Instalar cursores**, aguarde a confirmação e abra o jogo.

> **Primeiro teste em combate** — comece com Clássico em 48 px, aparência Normal. Se ainda perder a seta, compare com 64 px. Experimente o contorno branco em cenários escuros. [Veja como avaliamos a visibilidade](docs/visibilidade/README.md).

![Instalador com a edição Eclipse Celestial em dourado e prévia sobre dois fundos](docs/previas/instalador.png)

### Trocar, atualizar ou remover

Com o jogo fechado, abra `Instalar.bat` novamente. Para trocar a seleção, clique em **Instalar cursores**. Para voltar ao padrão do jogo, clique em **Desinstalar…** e escolha se quer manter ou apagar os arquivos.

O instalador atualiza 49 IDs e preserva as demais preferências. Antes de alterar uma configuração existente, cria `settings.json.backup-divine-prisma-<data>` em `addons\CustomCursors\`. Para recuperar uma configuração anterior, feche o jogo, guarde o arquivo atual e copie o backup desejado com o nome `settings.json`.

### Se algo não funcionar

| Sintoma | O que fazer |
|---|---|
| O ZIP não tem `Instalar.bat` | Use o **kit** em Releases. O arquivo *Source code* contém o código do projeto. |
| O jogo está na Steam | Em **Gerenciar → Procurar arquivos locais**, localize a pasta do executável e selecione-a no instalador. |
| Custom Cursors não encontrado | Confira no Nexus se o addon está instalado e ativo. Feche o jogo antes de tentar novamente. |
| Só a seta muda no contraste Alto | Nesse modo só a seta padrão foi mapeada. Experimente **Baixo** ou **Desligado** para usar os demais cursores. |
| O martelo não aparece ao reciclar | O jogo usa as setas circulares. O martelo é um extra disponível para seleção manual no addon. |
| A instalação falhou | Abra **Ver detalhes**. Se faltar um arquivo, extraia o ZIP inteiro em uma pasta nova. |

[Relatar um problema](https://github.com/divinegw/divine-prisma/issues/new) · Inclua a edição, o tamanho, o contraste do jogo e a mensagem exibida. Oculte dados pessoais dos caminhos de arquivos.

<details>
<summary>Instalação manual, sem executar scripts</summary>

Com o jogo fechado, faça uma cópia de `addons\CustomCursors\settings.json` se ele existir. O procedimento manual substitui toda a configuração.

1. Em `_arquivos`, copie a pasta da edição para `addons\CustomCursors\cursors\` dentro da pasta do jogo. O Clássico usa `divine-prisma`. As demais edições usam o nome da família, como `divine-prisma-orquidea`.
2. Em `_arquivos\manual (sem script)`, abra a edição, aparência, cor e tamanho desejados. Copie o `settings.json` dessa pasta para `addons\CustomCursors\`.
3. Abra o jogo e confira a seta. Para desfazer a troca, feche o jogo e restaure a cópia anterior.

</details>

<details>
<summary>Verificar o download e consultar os scripts</summary>

Compare o resultado abaixo com a linha do kit em [SHA256.txt](https://github.com/divinegw/divine-prisma/releases/latest/download/SHA256.txt). Execute o comando na pasta do ZIP.

```powershell
Get-FileHash .\divine-prisma-kit.zip -Algorithm SHA256
```

O [instalador](kit/_instalador) funciona localmente. O arquivo BAT inicia o Windows PowerShell com `-ExecutionPolicy Bypass` apenas para aquele processo. A interface usa [Mona Sans](kit/_instalador/fonts).

</details>

## YoloMouse e outros leitores de CUR

Extraia o [pacote CUR](https://github.com/divinegw/divine-prisma/releases/latest/download/divine-prisma-cur.zip), escolha uma pasta como `Magia espectral\Verde\48 px` e importe os arquivos no programa. Os nomes com `-brilho` indicam contorno branco. A pasta `todos os tamanhos` reúne cinco resoluções em cada arquivo. Os pontos de clique foram verificados no Windows. Falta validar o uso dentro do YoloMouse.

## Projeto e licenças

[Guia das edições](docs/README.md) · [Gerar e testar os pacotes](docs/desenvolvimento.md) · [Mapa de cursores](kit/_instalador/mapa.json) · [Estudo de visibilidade](docs/visibilidade/README.md)

Os desenhos usam [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br) e os scripts usam MIT. Consulte a [licença](LICENSE). Projeto independente, sem afiliação com ArenaNet, NCSOFT ou o autor do Custom Cursors. O uso de addons é por conta do jogador.

## English

**New in v2.1.0** — Pearl is available in all seven editions alongside Silver. [Compare the two colours](docs/previas/perola.png). To upgrade, close the game, extract the new kit to a fresh folder, run `Instalar.bat`, choose **Pearl** and click **Install cursors**.

**[Download the Windows installer](https://github.com/divinegw/divine-prisma/releases/latest/download/divine-prisma-kit.zip)** · [CUR files for YoloMouse](https://github.com/divinegw/divine-prisma/releases/latest/download/divine-prisma-cur.zip) · [Full English guide](kit/README.txt)

1. Install [Nexus](https://raidcore.gg/Nexus). In Guild Wars 2, press **Ctrl+O**, then select **Addons → Library → Custom Cursors → Install**. Close the game.
2. Extract the entire kit to a new folder. Run `Instalar.bat` beside the `_arquivos` folder.
3. Check the folder containing `Gw2-64.exe`. Choose an edition, colour, appearance and size. Start at 48 px, click **Install cursors** and wait for confirmation before launching the game.

Run the installer again with the game closed to switch editions or uninstall. Existing settings are backed up in `addons\CustomCursors\`. Only the default arrow is mapped in High contrast mode. For broader coverage, choose Low or Off.
