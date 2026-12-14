# Divine Prisma · Guia do projeto

[Instalação e downloads](../README.md) · [Visibilidade em combate](visibilidade/README.md) · [Teste com capturas](visibilidade/teste.html) · [Design do instalador](../DESIGN.md)

## Onde trabalhar

| Pasta | Finalidade |
|---|---|
| [Edições](edicoes) | Mestres das seis famílias raster. O Clássico é gerado por código. |
| [Prévias](previas) | Imagens do instalador e dos pacotes atuais. |
| [Estudos](estudos) | Explorações de arte e propostas futuras. |
| [Visibilidade](visibilidade) | Estudo de contraste, capturas e teste local. |
| [Desenvolvimento](desenvolvimento.md) | Geração, teste do instalador e mapa dos 49 IDs. |

Cada edição gera 1.600 PNGs e 1.920 arquivos CUR, incluindo os arquivos com cinco tamanhos. A pasta local `pack/` contém os PNGs. A distribuição atual fica em `dist/`, com os ZIPs individuais em `dist/edicoes/`.

## Edições e prioridades

| Edição | Estado | Fonte de trabalho | Próxima verificação |
|---|---|---|---|
| Clássico | Incluído no kit | [Gerador](../scripts/gw2_cursors.py) e [prévias](previas/classico) | Usar como referência em 48 e 64 px |
| Magia espectral | Incluída no kit | [Mestres](edicoes/magia-espectral/mestres) e [direção de arte](edicoes/magia-espectral/prompts.md) | Conferir mira e reviver sob efeitos claros |
| Bronze esmaltado | Incluído no kit | [Mestres](edicoes/bronze-esmaltado/mestres) e [direção de arte](edicoes/bronze-esmaltado/prompts.md) | Comparar o contorno em sombra e neve |
| [Orquídea](previas/orquidea.png) | Incluída no kit | [Símbolos](edicoes/orquidea/simbolos.png) e [desenhos originais](edicoes/orquidea/mestres) | Testar em combate na cor rosa |
| [Celestial](previas/celestial.png) | Incluída no kit | [Símbolos](edicoes/celestial/simbolos.png) e [desenhos originais](edicoes/celestial/mestres) | Testar em combate na cor dourado |
| [Eclipse Celestial](previas/eclipse-celestial.png) | Incluída no kit | [Símbolos](edicoes/eclipse-celestial/simbolos.png) e [desenhos originais](edicoes/eclipse-celestial/mestres) | Testar em combate na cor dourado |
| [Lótus Ancestral](previas/lotus-ancestral.png) | Incluída no kit | [Símbolos](edicoes/lotus-ancestral/simbolos.png) e [desenhos originais](edicoes/lotus-ancestral/mestres) | Testar em combate na cor rosa |
| Mosaico triangular | Evolução do Clássico em estudo | [Seta selecionada](estudos/prisma-verde/gw2-seta-angular-mosaico.png) e [variações](estudos/prisma-verde/variacoes.md) | Validar a silhueta antes de expandir para 20 desenhos |

## Fontes das quatro novas famílias

O [gerador](../scripts/gw2_cursors_familias.py) combina os mestres de seta, martelo e reviver com doze símbolos por edição. Nas pranchas da Orquídea, Celestial e Eclipse Celestial, a mão fechada e a de apontar foram substituídas pelos desenhos de `maos.png`. Para a fechada do Eclipse Celestial, o [punho revisado](edicoes/eclipse-celestial/punho.png) tem prioridade. A Lótus usa as mãos da prancha original. Veja a [comparação final das mãos](previas/maos.png).

O clique de reviver fica no centro da cruz. Apontar e ajustar usam a ponta do indicador. As setas circulares de reciclagem usam verde para disponível e vermelho para indisponível. Os atalhos manuais do addon continuam disponíveis para os desenhos opcionais. O [empacotador](../scripts/gw2_cursors_edicoes.py) verifica os 80 presets de cada nova família e monta quatro ZIPs independentes.

### Espaçamento das setas

O gerador ajusta a posição de cada símbolo à silhueta do ponteiro. A referência é um vão de aproximadamente 2 a 3 px na versão normal de 48 px. Nos martelos, a seta já faz parte da arte e cresce em torno da ponta. O contorno branco pode unir as bordas externas. Compare a [Orquídea](previas/orquidea.png) com a [Lótus Ancestral, a Celestial e a Eclipse Celestial](previas/espacamento-familias.png).

## Da proposta à distribuição

1. **Conceito.** Manter [referências originais](../arte/referencias) e registrar variações, decisão e motivo na pasta do estudo. Identificar uma única referência ativa por edição.
2. **Protótipo.** Comparar primeiro a seta com o Clássico. Usar o [protocolo de combate](visibilidade/README.md), registrar resultados de jogadores separados das simulações e conferir a ponta em escala real.
3. **Produção.** Usar o [gerador raster](../scripts/gw2_cursors_raster.py) para edições com mestres PNG. Manter os nomes dos desenhos e conferir o [mapa de IDs](../kit/_instalador/mapa.json). Gerar 20 desenhos × 8 cores × 5 tamanhos × 2 aparências por edição.
4. **Verificação.** Conferir transparência, limites do contorno, pontos de clique e prévias. O [auditor PNG](../scripts/gw2_cursors_audit_png.py) também escreve um ZIP no diretório pai do pack. O [verificador CUR](../scripts/gw2_cursors_check_cur.py) usa o Windows. Registrar separadamente testes no Nexus e no YoloMouse.
5. **Entrega.** Seguir a [montagem unificada](desenvolvimento.md#montar-a-distribuição-unificada), conferir instruções em português e inglês, prévias, ZIPs e hashes. Manter pack/ e dist/ como saídas locais.

## Biblioteca de estudos

- **Linguagem prismática** · [Facetas e Mosaico](estudos/prisma-verde/prompts.md) · [Estilos reinventados](estudos/prisma-reinventados/prompts.md) · [Novas ideias](estudos/prisma-novas-ideias/prompts.md) · [Guild Wars 2](estudos/prisma-guild-wars-2/prompts.md)
- **Temas** · [Dragões Anciões](estudos/dragoes-ancioes/prompts.md) · [Dragões V2](estudos/dragoes-ancioes/v2/prompts.md) · [Necromante](estudos/necromante/prompts.md) · [Necromante V2](estudos/necromante/v2/prompts.md) · [Marfim funerário](estudos/necromante/marfim-funerario/variacoes/prompts.md)
