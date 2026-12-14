# Visibilidade em combate

14/12/2026 · Estudo inicial · [Dados](medidas.csv) · [Teste de busca](teste.html) · [Índice do projeto](../README.md)

**Para quem perde o cursor, começaria pelo Clássico normal a 48 px e experimentaria 64 px se necessário.** Entre as setas verdes a 48 px, o Clássico normal foi o mais consistente quando o fundo mudou. No fundo escuro, porém, a Magia espectral com contorno teve o maior resultado. A decisão depende de onde o jogador perde a seta.

A pergunta da guilda é se o jogador reencontra o ponteiro no meio dos efeitos. Medimos uma parte disso, a quantidade de pixels que se destacam do fundo por luminosidade. Ainda faltam tempos de busca de jogadores, comparação com a seta original do GW2 e partidas reais. Nenhum pack tem vantagem comprovada sobre o padrão do jogo.

## O que muda com o cenário

Seta verde a 48 px. Cada número é a média de pixels com contraste de pelo menos 3:1 em quatro posições do mesmo fundo sintético. Valores arredondados. A última coluna mostra o menor resultado da linha. Mais pixels indicam uma área maior de contraste forte.

| Edição e aparência | Sombra | Neve | Fogo | Veneno | Gelo | Multidão | Pior fundo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Clássico normal | 339 | 309 | 317 | 278 | 266 | 326 | **266** |
| Clássico com branco | 322 | 185 | 252 | 201 | 188 | 268 | 185 |
| Magia normal | 249 | 126 | 155 | 118 | 111 | 180 | 111 |
| Magia com branco | 348 | 72 | 238 | 128 | 103 | 277 | 72 |
| Bronze normal | 159 | 311 | 147 | 192 | 205 | 143 | 143 |
| Bronze com branco | 290 | 196 | 215 | 168 | 164 | 242 | **164** |
| Mosaico normal | 262 | 177 | 171 | 141 | 152 | 205 | 141 |
| Mosaico com branco | 340 | 116 | 228 | 145 | 139 | 267 | 116 |

- **Clássico.** A seta normal tem 670 pixels com opacidade de pelo menos 50%. Com contorno são 522. Ao selecionar o branco também se reduz o corpo da seta. Entre as sete cores normais, o pior fundo varia de 255 a 272 pixels. Trocar de cor teve efeito menor que trocar de aparência nesta métrica.
- **Magia espectral.** O branco recupera área em sombra e multidão, mas a neve expõe uma fragilidade. Antes de alterar as chamas, testar uma borda escura contínua em volta do núcleo e conferir a mira em fundos claros.
- **Bronze esmaltado.** Testar o contorno primeiro em cenas mistas. Na sombra passa de 159 para 290. Na neve o normal preserva mais área. A seta de inimigo, sempre vermelha no mapa atual, também melhora no pior fundo com o branco, de 138 para 162.
- **Mosaico triangular.** Como evolução do Clássico, ainda perde área útil. No pior fundo, a seta normal entrega cerca de 53% da área de contraste do Clássico. Sua área opaca é 79% da do Clássico (529 contra 670). A diferença de tamanho explica apenas parte da distância. A contribuição da cor, do recorte e das facetas precisa de testes separados.

### A conclusão se mantém nos outros desenhos?

A 48 px, para cada combinação de desenho e cor, tomamos seu pior fundo. A mediana reúne 20 desenhos × 7 cores por aparência, com o mesmo peso para todos. As colunas seguintes isolam estados importantes do [mapa do instalador](../../kit/_instalador/mapa.json). Cada par mostra **normal / branco**.

| Edição | Mediana do pack | Inimigo vermelho | Mira verde | Reviver verde |
|---|---:|---:|---:|---:|
| Clássico | 264 / 234 | 261 / 201 | 321 / 258 | 321 / 264 |
| Magia espectral | 106 / 79 | 134 / 125 | 39 / 23 | 67 / 44 |
| Bronze esmaltado | 145 / 151 | 138 / 162 | 104 / 143 | 149 / 157 |

A tendência geral se repete. A mira vazada naturalmente ocupa menos área. Compare miras entre si e confira se o centro continua livre para mirar. A mediana inclui desenhos opcionais e não representa a frequência com que cada estado aparece em combate. No modo Alto, só a seta padrão está mapeada. Para testar transições, prefira Desligar ou Baixo.

### Tamanho e obstrução

Pior fundo da seta verde normal, em pixels de contraste forte.

| Edição | 32 px | 48 px | 64 px | 96 px | 128 px |
|---|---:|---:|---:|---:|---:|
| Clássico | 106 | 266 | 479 | 1.159 | 2.082 |
| Magia espectral | 38 | 111 | 200 | 483 | 917 |
| Bronze esmaltado | 62 | 143 | 269 | 649 | 1.127 |
| Mosaico | 59 | 141 | 275 | 668 | 1.121 |

A 64 px, o Mosaico alcança uma área próxima à do Clássico a 48 px, mas ocupa mais tela. Como a contagem favorece desenhos maiores, conferir se a ponta deixa visíveis o alvo, o chão e os indicadores de perigo. A tabela não justifica adotar 128 px como padrão.

## Decisão de arte para o Mosaico

Manter a [referência escolhida](../estudos/prisma-verde/variacoes.md). Antes de produzir a família inteira, comparar três versões verdes na mesma caixa de 48 px, alinhadas pelo ponto de clique.

1. Usar o protótipo atual como controle. Preservar a ponta e as divisões triangulares.
2. Ampliar só o corpo até aproximar a área ocupada da seta clássica. Conferir o recorte a 32 px.
3. Sobre a segunda versão, testar uma linha externa escura contínua com uma faixa interna clara. Concentrar as divisões pequenas no centro e manter a ponta legível. Conferir a versão com branco separadamente.

Levar a melhor candidata para 64 px, vermelho de inimigo, mira e reviver. Como critério de projeto proposto, avançar para as demais peças quando a candidata igualar ou superar o Clássico no tempo mediano de busca sem aumentar erros, perdas ou obstrução em cenas claras e escuras. Se os resultados variarem entre jogadores, publicar a diferença por cenário e repetir a comparação antes de substituir a referência.

## Como validar com a guilda

1. Abrir [teste.html](teste.html) localmente, mantendo [setas.js](setas.js) ao lado. Escolher ou colar uma captura própria sem cursor. Clicar na cena para comparar as quatro originais e as quatro propostas no mesmo recorte. O modo “Como no estudo” aplica o halo branco apenas ao Bronze. O arquivo permanece no navegador. Registrar resolução, escala, zoom e cenário. Os tamanhos no navegador são em pixels CSS.
2. Fazer uma rodada de treino. Depois usar as mesmas três capturas para todos, por exemplo chefe com efeitos claros, terreno escuro e grupo denso em WvW. Alternar a ordem de 48 e 64 px entre participantes. Salvar o CSV após cada rodada com código anônimo, cenário e tamanho.
3. Cada rodada sorteia 32 tentativas, uma por quadrante para cada edição e versão. “Ambos na rodada” inclui as duas aparências em 64 tentativas. O original e a proposta compartilham a posição da ponta por edição, aparência e quadrante. A coluna version distingue original de proposta. A resposta indica o quadrante. O CSV registra a ordem nas linhas, tecla zero para tempo esgotado e limite de 3.000 ms. Comparar por pessoa e fundo a mediana dos acertos, erros e expirações. Quatro tentativas por condição são exploratórias. Repetir as rodadas antes de decidir.
4. Em jogo, comparar o cursor original, o Clássico e o candidato em blocos de mesma duração e atividade, alternando a ordem. Contar episódios em que foi preciso mexer o mouse para achar o cursor, cliques errados e indicadores encobertos. Registrar as trocas de seta para inimigo, mira e reviver. Separar falhas de mapeamento. O teste estático não mede movimento, precisão da ponta nem atenção dividida.

## Método e reprodução

Após [gerar os packs](../../README.md#montar-a-distribuição-unificada), executar na raiz com Python, Pillow, NumPy e SciPy.

~~~powershell
python scripts/gw2_cursors_visibilidade.py
~~~

O [script](../../scripts/gw2_cursors_visibilidade.py) gera medidas.csv e setas.js. O teste incorpora também os PNGs e pontos de clique das [propostas](propostas), que ficam fora da série histórica do CSV de medidas. São 4.200 PNGs dos packs e dez renderizações temporárias da [seta verde](../estudos/prisma-verde/gw2-seta-angular-mosaico.png) pelo gerador raster, incluindo os dois acabamentos. O Mosaico ainda não tem pack, cores alternativas ou ponto de clique validado em jogo.

Os seis campos de cor usam gradientes, ruído e anéis com semente fixa. “Multidão” simula sobreposição de tons claros e escuros. Cada cursor é alinhado pelo ponto de clique em quatro posições por campo, com repetição nas bordas. São 101.040 composições. Para cada pixel com alfa ≥ 16/255, o script compõe em sRGB, lineariza os canais e compara a luminância resultante com a do mesmo pixel de fundo, usando (L maior + 0,05) / (L menor + 0,05). A coluna area conta pixels com alfa ≥ 128/255. A coluna minimo guarda a menor média entre cenários.

O corte de 3:1 é uma escolha de triagem. A medida não avalia contraste de cor isolado, continuidade da silhueta, daltonismo, saliência periférica ou velocidade de localização. Um fragmento brilhante e uma ponta nítida podem ter a mesma contagem. Os cenários são artificiais e não estimam a distribuição de cenas do GW2.

O trabalho de [Rosenholtz e colaboradores sobre complexidade visual](https://persci.mit.edu/research/clutter) fundamenta a necessidade de testar fundos concorridos. A [pesquisa de Baudisch e colaboradores sobre ponteiros em movimento](https://www.patrickbaudisch.com/publications/2003-Baudisch-Interact03-HighDensityCursor.pdf) motiva separar busca estática e rastreamento. Nenhum desses estudos avaliou a Divine Prisma.
