# Divine Prisma · Instalador

## Produto

O instalador aplica uma edição de cursores ao Guild Wars 2 pelo Custom Cursors do Nexus. A ação principal da janela é instalar a seleção atual.

## Público e voz

Jogadores que precisam escolher edição, cor, aparência e tamanho. Use rótulos diretos em português do Brasil e inglês. Os avisos indicam o próximo passo possível.

## Direção visual

Janela escura, compacta e sóbria. O dourado destaca a ação principal e a seleção. As cores das paletas são amostras dos produtos. A prévia usa os cursores do pacote em fundos claro e escuro.

## Marca

Emblema da DIVINE, tons de grafite, dourado e prata. A tipografia é [Mona Sans](https://github.com/github/mona-sans), carregada pelo instalador a partir do ZIP. O sistema de design da janela vive em [`kit/_instalador/divine-ui.cs`](kit/_instalador/divine-ui.cs).

## Referências

- [Janela anterior](docs/previas/classico/instalador.png) para preservar a identidade da DIVINE e as opções do instalador.
- [Prévias por edição](docs/previas) para comparar a leitura dos cursores em tamanhos e fundos diferentes.

## Restrições

Aplicativo WinForms offline, compatível com Windows PowerShell 5.1. O instalador usa os cursores que acompanha no ZIP e o mapa existente do Custom Cursors. A interface precisa funcionar com teclado, caminhos longos e escala de tela elevada.

## Decisões

- 11/12/2026 · Configuração à esquerda e prévia persistente à direita. A escolha fica visível durante toda a montagem.
- 11/12/2026 · A prévia mostra a seta sobre dois fundos. O rodapé reserva um lugar fixo para a ação e seu resultado.
- 11/12/2026 · Estados da janela incluem procura e pasta inválida, dependências ausentes, jogo aberto, pronto, operação em curso, sucesso e erro. Os detalhes da sessão ficam sob demanda.
- 11/12/2026 · Mona Sans regular para leitura, seminegrito para controles e negrito no título. Os rótulos e campos de texto usam suavização em tons de cinza para evitar franjas de cor na interface. As edições cabem em uma linha.

## Questões em aberto

- Verificar visual e operação no Guild Wars 2 em uma sessão real.

- 14/12/2026 · As sete edições ocupam duas linhas de quatro e três opções. Os ícones das novas edições mostram suas cores originais. A prévia usa a cor selecionada.

A prévia exibe a seta selecionada em tamanho real, sobre fundos claro e escuro, com quatro exemplos de uso logo abaixo.
