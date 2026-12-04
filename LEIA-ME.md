# Site de leitura — ANTEMANHÃ

Site estático, sem dependências: um `index.html` (HTML, CSS e JavaScript juntos), os textos das duas edições em `data/` e as capas em `img/`. Não precisa de servidor especial nem de banco de dados.

## Estrutura

```
index.html              página inicial + leitor
data/pt.json            edição em português (gerado)
data/en.json            edição em inglês (gerado)
data/*.meta.json        resumo leve para a página inicial (gerado)
img/thumb.jpg           imagem de compartilhamento do link
img/capa-pt-560.jpg     capa PT (versão leve)
img/capa-pt-1000.jpg    capa PT (telas grandes)
img/capa-en-*.jpg       capa EN
content/pt/livro.json   título, autoria, sinopse, edição, texto alternativo da capa (PT)
content/pt/capitulos/   capítulos em português (.md)
content/en/book.json    o mesmo para a edição em inglês
content/en/chapters/    capítulos em inglês (.md)
tools/build_content.py  transforma content/ em data/*.json
```

## Atualizar o texto do livro

1. Substitua ou edite os arquivos `.md` em `content/pt/capitulos/` e `content/en/chapters/`. A ordem é a alfabética dos nomes (`cap_01…`, `cap_24b…`).
2. Rode `python3 tools/build_content.py` (Python 3, nada a instalar).
3. Publique de novo a pasta `data/`.

Marcação aceita: `# PARTE I — TÍTULO` (abertura de parte), `## 12. Título` (capítulo), `## Título` (interlúdio sem número), `---` (quebra de cena), `**3.**` (número de seção), `*itálico*`, `**negrito**`.

Observação: nos capítulos do projeto, a Parte III não tem cabeçalho. Nas cópias daqui, acrescentei `# PARTE III — O REGISTRO` no início de `cap_19_a_clinica.md` e `# PART III — THE RECORD` em `ch_19_the_clinic.md`. Ao copiar versões novas desses arquivos, mantenha essa linha.

## Biografia do autor

Fica em `content/pt/livro.json` (`aboutTitle`, `bio`) e `content/en/book.json`. Cada parágrafo é um item da lista `bio`. O site em português mostra a versão em português, e o site em inglês a versão em inglês. Depois de editar, rode o script.

## Mensagens dos leitores (seção "Escreva para o autor")

No `index.html`, procure `const CONTACT`:

```
const CONTACT = { endpoint: "", email: "" };
```

O site tenta, nesta ordem:

1. **`endpoint`**: um serviço de formulários que repassa cada mensagem para o seu e-mail. Recomendo o Formspree (plano gratuito): crie a conta, crie um formulário e copie o endereço, algo como `https://formspree.io/f/abcdwxyz`. Serviços parecidos: Web3Forms, Getform. Use isso no site hospedado fora do claude.ai.
2. **Base de dados do site no claude.ai**: na versão publicada como artefato, as mensagens ficam guardadas na coleção `mensagens`, que só você lê. Ela só aceita mensagens de quem entrou no Claude e tem permissão de Colaborador ou acima no artefato. Leitores de fora, por um link público, não conseguem gravar.
3. **Nenhum dos dois**: o formulário avisa que o envio não está disponível. Se você preencher `email`, o aviso mostra esse endereço como alternativa.

Campos enviados: nome, e-mail (opcional), mensagem, idioma da página e data. Há um campo invisível contra robôs.

## Trocar capa, título, autoria e sinopse

- Título, subtítulo, autoria, frase de destaque, sinopse, linha de edição e texto alternativo da capa: `content/pt/livro.json` e `content/en/book.json`. Depois rode o script.
- Capa: substitua os arquivos em `img/` mantendo os nomes (560 e 1000 px de largura, JPEG). A proporção esperada é 3:4 (1792×2400); outra proporção funciona, mas mude `width`/`height` da tag `<img id="bk-cover">` em `index.html`.

## Endereço e publicação

- Site: https://antemanha.pages.dev (Cloudflare Pages). Também em https://gbgarcia10-sys.github.io/antemanha/ enquanto o repositório for público.
- Endereços com idioma fixo: https://antemanha.pages.dev/en (abre em inglês) e https://antemanha.pages.dev/pt (abre em português). Ficam em `en/index.html` e `pt/index.html`, com prévia de link no idioma certo.
- Cada envio para o GitHub (branch `main`) é publicado sozinho pela Cloudflare em cerca de um minuto.

## Recursos

- **Prévia de link** (WhatsApp, redes sociais): meta tags no início do `index.html`, imagem `img/og.jpg` (1200×630).
- **Continuar de onde parou**: aparece na página inicial quando a pessoa já leu algo (guardado no navegador dela).
- **Fontes do leitor**: Literata (padrão), Times New Roman, Garamond, Georgia, Baskerville, Palatino, Arial e Atkinson Hyperlegible (leitura fácil). Usa a fonte do aparelho quando existe; senão carrega do Google só a escolhida (Tinos, EB Garamond, Gelasio, Libre Baskerville, Domine, Arimo, Atkinson). Lista em `FONTS` no `index.html`.
- **Celular deitado**: em telas com menos de 560 px de altura o leitor fica compacto e, no modo Automático, mostra duas páginas lado a lado.
- **Páginas na tela** (ajustes Aa): Automático, Uma ou Duas. "Duas" só vale em telas com pelo menos 560 px de largura; abaixo disso o leitor mostra uma e avisa.
- **Ouvir o livro**: botão de fone no leitor. Usa a voz do próprio aparelho (Web Speech API, sem custo e sem servidor), começa na frase que está na tela, destaca a frase lida, vira as páginas e passa de capítulo sozinho. Pausa, parar, velocidade (0,8× a 1,75×) e escolha de voz ficam na barra que aparece embaixo; a escolha é lembrada. Virar a página à mão interrompe a leitura. A qualidade e as vozes disponíveis dependem do aparelho; no celular, a leitura costuma parar se a tela bloquear.
- **Tempo de leitura**: minutos de cada capítulo nos sumários e o total do livro na página inicial, calculados a 230 palavras por minuto (constante `WPM` no `index.html`; as palavras vêm de `tools/build_content.py`). No rodapé do leitor aparece quanto falta no capítulo.
- **Marcações**: o ícone de marcador no leitor guarda a página; ao selecionar texto, o botão **Destacar** pinta o trecho de amarelo. Tudo fica em Sumário › Marcações, com atalho e lixeira, e é guardado só no navegador do leitor (`antemanha.marks.pt` / `.en`). Cada destaque também soma, de forma anônima, no contador de trechos (`tipo: mark`), e o painel mostra os **trechos mais destacados**. Os destaques ficam presos ao número do parágrafo: se o texto de um capítulo mudar muito, destaques antigos dele podem cair no lugar errado.
- **Busca no livro**: ícone de lupa no leitor; ignora acentos e maiúsculas.
- **Compartilhar trecho**: ao selecionar texto no leitor aparece o botão; o trecho (até 600 caracteres) vai com o crédito e o link.
- **Limite de cópia**: copiar mais de 1.000 caracteres do leitor leva só o começo; toda cópia leva a linha de crédito. Não impede quem tem conhecimento técnico.
- **Google Play Livros**: as duas edições estão em análise (PT GGKEY:ZZ4J1KQAH4R, EN GGKEY:D519Q0PWUEN). No `index.html`, cada cartão de idioma em "Leve o livro com você" tem um selo `<span class="soon">` e um aviso "em análise". Quando o livro aparecer na loja, troque o `<span class="soon">` por `<a href="LINK-DA-LOJA">` (sem a classe) e apague o aviso.
- **Baixar**: arquivos em `baixar/` (PDF e ePub de cada edição). Ao atualizar o livro, gere e troque esses arquivos também.
- **Aplicativo (PWA)**: `manifest.webmanifest`, ícones em `img/icon-*.png` e `sw.js` (funciona sem internet depois da primeira visita). **Ao mudar o site, aumente `VERSION` em `sw.js`** (ex.: `antemanha-v2`) para que quem instalou receba a versão nova.
- **Inscrição para novidades** (seção "Receba as novidades"): o e-mail vai para o mesmo Formspree das mensagens, com assunto "Antemanhã — nova inscrição (PT/EN)" e o campo `tipo: inscricao-novidades`. A lista fica no painel do Formspree. Atenção ao limite do plano gratuito do Formspree, que vale para mensagens e inscrições somadas.
- **Contador de leitura por capítulo**: o leitor envia, uma vez por navegador e por capítulo, só a edição e o número do capítulo para `functions/api/progresso.js` (Cloudflare Pages Function), que soma no armazenamento KV ligado como `CONTADOR`. Nada pessoal é guardado. Os downloads de `baixar/antemanha-(pt|en).(pdf|epub)` são contados no servidor por `functions/baixar/[[path]].js` (chaves `pt:dl-pdf`, `en:dl-epub` etc.). Trechos compartilhados (botão Compartilhar), copiados (Ctrl+C) e destacados (botão Destacar) também são contados, uma vez por navegador e por trecho, guardando só o texto do livro (chaves `pt:trecho:<seção>:<hash>`); o link do crédito leva `?via=trecho`, e quem chega por ele soma em `pt:chegada-trecho`. Painel em https://antemanha.pages.dev/painel/ (não aparece no Google). Sem o KV ligado, o site funciona normalmente e o painel avisa que o contador está inativo.
- **Aviso de IA**: em "Conheça o autor" (`aiNote`) e no rodapé (`aiShort`), nas duas línguas, o site informa que o livro foi criado com ajuda de inteligência artificial.
- **Painel com senha**: `functions/painel/_middleware.js` pede senha para /painel e /painel/dados (os números). A senha é a variável secreta `PAINEL_SENHA` nas configurações do projeto na Cloudflare (Workers & Pages → antemanha → Settings → Variables and Secrets); sem ela, o painel fica aberto. O nome de usuário pode ser qualquer um. Depois de 5 senhas erradas, o endereço fica bloqueado por 15 minutos (chave `auth-falhas:` no KV). `/api/progresso` só aceita POST (as contagens), e GET devolve 405.
- **Leitura sem internet**: as contagens vão para uma fila no aparelho (`antemanha.fila`) e são enviadas quando a conexão volta (eventos online, ao abrir e ao voltar para a aba). Quem lê no metrô ou com o app offline também é contado.
- **Leitura por capítulo**: além de contar quem abre cada capítulo, o site divide cada capítulo em 20 faixas e guarda no navegador quais passaram pela tela (`antemanha.lidas.pt`); registra (uma vez por navegador) quando o leitor abre o capítulo e quando já viu 25%, 50%, 75% e 100% das faixas. Cair direto no fim do capítulo (botão anterior, sumário, busca) não conta como leitura (`{ed, s, p:[...]}` → chaves `pt:12:p0`, `pt:12:p25`...). O painel mostra, por capítulo, as pessoas que chegaram, a média de páginas lidas e quantos leram até o fim. Começou em 01/12/2026.
- **De onde vieram os leitores**: endereços curtos em `_redirects` (antemanha.pages.dev/tiktok, /reels, /insta, /youtube, /wattpad, /zap, /x, e /en/tiktok, /en/reels para a edição em inglês) levam ao site com `?via=...`. O site soma uma vez por navegador em `pt:chegada-tiktok` etc., e o painel mostra a seção "De onde vieram os leitores". Para uma origem nova, acrescente-a em `ORIGENS` no `index.html`, em `functions/api/progresso.js`, no painel e no `_redirects`.
- **Estatística de visitas**: Cloudflare Web Analytics, ativada no painel do projeto (Workers & Pages → antemanha → Metrics). Não usa cookies.

## Rodar localmente

```
cd site
python3 -m http.server 8000
```
Abra http://localhost:8000. (Abrir o `index.html` direto do disco não funciona, porque o navegador bloqueia a leitura de `data/*.json` fora de um servidor.)

## Publicar

Qualquer hospedagem estática serve (GitHub Pages, Netlify, Cloudflare Pages, um servidor comum). Se puder configurar cabeçalhos, este é um bom ponto de partida:

```
Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; script-src 'self' 'unsafe-inline'; connect-src 'self'
```

## Decisões e limites

- **Paginação:** o texto é paginado pelo próprio navegador (colunas CSS), por capítulo. O número de páginas muda com o tamanho da tela e da letra; por isso o progresso no livro é mostrado em porcentagem.
- **Texto real, não imagens:** dá para selecionar, copiar e usar leitor de tela.
- **Público é público:** o site não protege contra cópia. Quem tiver o endereço lê e pode baixar o texto. Acesso restrito exigiria login (e um servidor que confira quem entra), o que este site não tem.
- **Memória:** idioma, tema, tamanho da letra, tipo de virada e o ponto de leitura de cada edição ficam no navegador da pessoa (localStorage). Não vão para nenhum servidor e não passam de um aparelho para outro.
- **Virada de página:** animação 3D em CSS. Com "movimento reduzido" ligado no sistema, ou se o navegador não suportar 3D, a troca vira um esmaecimento simples. A pessoa também pode escolher "Simples" nos ajustes.
- **Gestos:** deslizar o dedo vira a página. Com mouse, o arraste fica livre para selecionar texto; use as setas da tela ou do teclado (← → PageUp PageDown espaço).
- **Fontes:** Cormorant Garamond (títulos) e Literata (texto), do Google Fonts. Claro, Escuro, Sépia e Matrix usam a mesma fonte (Literata) e mudam só as cores. O tema Terminal tem as cores do Matrix com a fonte IBM Plex Mono. Sem internet, o site usa fontes do sistema.
- **Hifenização:** depende do navegador. Em telas muito estreitas o texto fica alinhado à esquerda para evitar espaços grandes.

## Leitura imersiva

Botão "Leitura imersiva" no topo do leitor (ícone de chama). Vem desligado; a escolha fica guardada no aparelho.
Quando ligado:

- **Cores pelo clima da história:** o fundo do leitor vai da noite (início) ao mais escuro (cativeiro) e clareia na antemanhã (A carta). Alguns capítulos têm cor própria (Tóquio, o baile, Bia, O fundo, a clínica, a guerra, a feira, o hashrate, o cativeiro, a sala, a fuga, o enterro, a carta).
- **Cenas:** a página escurece aos poucos na overdose da Bia (cap. 17) e no chão do quarto (cap. 18); a luz cai nos apagões (cap. 24 e 29); a letra fica vermelha nas cenas de tortura (cap. 28 e 30) e no começo da fuga (cap. 32); um clarão branco em dois momentos do cativeiro (sem piscar rápido, e desligado para quem pediu menos movimento no aparelho); a luz vermelha da câmera no enterro da Bia (cap. 18); e no escuro total da fuga (cap. 32) só se enxerga onde o mouse ou o dedo ilumina.
- **Documentos:** palavras sublinhadas com ◦ abrem cartões: a lata, o caderno, o relógio de bolso, a moeda digital, o saquinho, o telão de Tóquio, o Plano Cruzado, a blockchain (interativa), a ordem do ouro de 1933, a Carteira Cidadã, as doze palavras (escondidas), a pedra de Yap, o papelão da feira e o hashrate (contador). Nenhum conta o que vai acontecer.

Tudo isso fica no fim do `index.html`, nas listas `IMV_MOOD` (cores), `IMV_FX` (cenas, por número de parágrafo), `IMV_LINKS` (palavras) e `IMV_DOCS` (cartões). Os números de parágrafo valem para PT e EN.

### Documentos (versão 2)

São 31 documentos. Os novos:

- **Interativos:**
  - o **aplicativo da Carteira Cidadã**, com o slogan "Seu dinheiro, protegido.": abertura, saldo, extrato, onde pode usar e pagar com QR (recusa as categorias proibidas); no cap. 24 aparece a tela bloqueada;
  - a **caderneta de Seu Antônio**, para folhear de Cz$ a R$, até o saldo de R$ 10.312,00;
  - o **recibo de A.V.**, em que dá para destacar a 1ª via e ver o carbono;
  - o **envelope com o lacre**, que se rompe ao toque;
  - o **quadro da Dani**, que converte pães em real de papel, cimento e bitcoin;
  - a **folha do Davi**, com as palavras reveladas uma a uma.
- **Cartões que viram ao toque:** o do Coletivo, o de Arthur para Kenji, o de Felipe (Banco Andrade), os dois anônimos, o do inspetor Salles e o do Dr. Otávio Brandão.
- **Livros da Dani:** uma página de cada livro de Contabilidade, com o que ela grifou (dá para tirar o marca-texto).
- **Avisos e TV:** a folha na porta da cooperativa e o jornal da noite com a tarja LEI BEATRIZ.
- **A carta de Arthur na íntegra:** é montada do próprio texto do capítulo 35 e termina com as doze palavras. Aparece só no fim da carta.

As doze palavras do Davi e as de Arthur são palavras reais da lista BIP39 (em `IMV_WORDS`). Elas não formam carteira nenhuma, porque a soma de verificação não fecha.

Onde ver:

- **Aba "Documentos" no Sumário do leitor:** mostra só os documentos dos capítulos que a pessoa já alcançou.
- **Galeria completa:** antemanha.pages.dev/?docs=pt (ou ?docs=en). Os botões estão no painel do autor, em "Documentos da leitura imersiva".

### O capítulo do hashrate (24b) como terminal

Com a leitura imersiva ligada, o capítulo 24b vira uma tela de terminal: fundo preto, letra verde de máquina de escrever e um cursor piscando. O texto vai sendo digitado:

- **Ritmo:** é mais rápido nas partes técnicas e mais lento nas frases curtas e nas mensagens do celular. "TRABALHANDO" sai letra por letra.
- **Erros:** de vez em quando troca ou erra uma letra e corrige.
- **Hesitação:** na mensagem que Edu não manda, escreve "Quem é?", apaga, espera e escreve de novo.

Tocar no texto (ou apertar Enter) pula a digitação da página. O que já foi digitado não se repete. Quem pediu menos movimento no aparelho vê o texto pronto.

A velocidade geral fica em `IMV_RATE` (1 = velocidade original; 0,7 = 30% mais devagar). O ritmo por parágrafo fica em `IMV_SPD` e as hesitações em `IMV_HESIT`, no fim do `index.html`.

### Tema Terminal

O tema "Terminal" (em Texto e tema) agora tem o visual do capítulo do hashrate: fundo preto esverdeado com linhas finas, letra verde de máquina com um leve brilho e destaques em âmbar. Dá para ler o livro inteiro assim. A digitação animada só acontece com a leitura imersiva ligada. Nesse caso o livro todo vai sendo digitado, com erros corrigidos de vez em quando. O ritmo especial (rápido, lento, hesitações) é só do capítulo 24b. No tema Terminal a leitura imersiva não troca as cores por capítulo, mas mantém as cenas (escuro, letra vermelha, lanterna, flash) e os documentos.

## Barra do capítulo (passar páginas arrastando)

A barra no rodapé do leitor mostra o quanto do capítulo já passou. Arrastando a bolinha, as páginas passam. Um balão mostra o número da página, a bolinha pulsa a cada página e o celular dá uma vibração curta (no Android; o iPhone não deixa sites vibrarem). Também funciona com as setas do teclado quando a barra está selecionada. As páginas que passam enquanto se arrasta não contam como lidas no painel: só a página onde a pessoa solta.

## Tela cheia

Um botão redondo e flutuante, com quatro cantinhos, fica no canto de baixo, à direita, da página. Ele também está em "Texto e tema" > Tela cheia, e no computador a tecla F liga e desliga.

Na tela cheia some tudo: o topo, o rodapé, as setas e as opções. A página ocupa a tela inteira e o botão fica quase transparente, só para sair. Para passar a página: deslizar o dedo, tocar na borda direita ou esquerda da tela, ou usar as setas do teclado. Esc também sai.

No Android e no computador, as barras do navegador também somem. No iPhone as opções do livro somem, mas as barras do Safari ficam. Para tirar essas também, é preciso adicionar o site à Tela de Início, e o painel explica como.

## Ícone do aplicativo

O ícone (quando a pessoa instala o site como aplicativo, e a aba do navegador) é o desenho da Limiar: duas linhas verticais e uma embaixo, a porta vista de frente, em cor de marfim sobre o degradê da noite para a antemanhã. Arquivos: `img/icon-limiar-192.png`, `img/icon-limiar-512.png`, `img/apple-touch-icon.png` e `img/favicon-32.png`.
