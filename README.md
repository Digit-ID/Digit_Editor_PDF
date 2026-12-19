# DigiPDF

Ferramenta de PDF do departamento de Investigação e Desenvolvimento da **Digit**.
Feita para substituir os sites gratuitos de PDF onde, hoje, os ficheiros dos clientes são carregados para servidores desconhecidos.

**Os teus ficheiros nunca saem deste dispositivo.**

---

## Privacidade — a regra que manda em tudo o resto

Todo o processamento acontece dentro do separador do navegador. Nenhum ficheiro, byte
ou metadado é enviado para lado nenhum:

* sem servidores e sem contas;
* sem APIs externas;
* sem analítica nem contadores de utilização;
* sem carregamentos, sem cópias, sem histórico;
* nada é gravado em disco a não ser aquilo que o utilizador manda descarregar.

As únicas duas coisas guardadas no navegador são a preferência de tema
(`digipdf_tema`) e a de idioma (`digipdf_lang`). Nada mais.

Depois de a página carregar, o DigiPDF funciona **sem ligação à internet** — todas as
bibliotecas estão dentro da pasta `vendor/`, com versões fixas, e nada é carregado de
CDN em tempo de execução. Ao fechar o separador, tudo desaparece da memória.

Isto é verificável: o ficheiro `index.html` não contém uma única chamada a `fetch`,
`XMLHttpRequest`, `WebSocket`, `EventSource` ou `navigator.sendBeacon`, nem um único
endereço `http://` ou `https://`. Numa sessão completa (abrir vários PDF, editar,
converter para Excel e Word, converter Word para PDF) o navegador só faz
pedidos ao próprio site: o `index.html` e os ficheiros de `vendor/` (o leitor de QR e os
descodificadores de imagem do pdf.js só são pedidos quando fazem falta). Desde 12/2026 há
uma segunda barreira: uma Content-Security-Policy que proíbe ao navegador qualquer ligação
para fora do site (ver «Segurança»).

---

## O que faz

### Editor de páginas
* Abrir vários PDF ao mesmo tempo — as páginas de todos aparecem numa grelha única,
  cada uma marcada com a cor do ficheiro de origem. É assim que se juntam documentos.
* Rodar −90°, +90° e 180°.
* Reordenar por arrasto, incluindo grupos de páginas selecionadas.
* Eliminar, duplicar, mandar para o início ou para o fim.
* Extrair a seleção para um PDF novo.
* Dividir por intervalos (`1-3, 7, 9-12`), a cada N páginas, ou uma página por
  ficheiro — vários resultados saem dentro de um ZIP.
* Selecção por clique, `Shift` (intervalo) e `Ctrl`/`Cmd` (uma a uma).
* Desfazer e refazer **sem limite de passos**.
* Atalhos: `Ctrl+A`, `Delete`, `[`, `]`, `Ctrl+S`, `Ctrl+Z`, `Ctrl+Shift+Z`, `Esc`.

### Editar uma página
* Duplo clique numa miniatura — ou o botão do lápis no pé dela — abre essa página
  sozinha, em grande, num editor próprio.
* Os parágrafos que têm texto por baixo ficam marcados. Ao clicar num deles escreve-se
  dentro dele, com o tamanho, a entrelinha, a cor e o alinhamento medidos no original.
* Escrever texto novo em qualquer sítio, tapar uma zona, inserir uma imagem ou
  assinatura (PNG ou JPEG), desenhar linhas e retângulos. Tudo se move e redimensiona.
* **Repor o texto original** devolve o texto exacto enquanto o PDF não for guardado.
  As alterações entram no histórico geral: desfazer e refazer sem limite de passos.
* **Aplicar à página** volta à grelha com as alterações postas — a miniatura passa a
  mostrar quantas são — e é o **Guardar PDF** normal que as escreve no ficheiro.
  Também dá para descarregar só aquela página, já alterada.

### Faturas → Excel pelo código QR
* Lê o código QR de muitas faturas de uma vez — PDF ou imagem (JPG, PNG, WEBP…) — e
  cria uma folha com uma fatura por linha: o nome do ficheiro e os 40 campos definidos
  nas Especificações Técnicas da AT (Portaria n.º 195/2020).
* Funciona com faturas digitalizadas: ler um QR é descodificar uma imagem, não é OCR.
* As faturas repetidas (mesmo emitente e mesmo ATCUD) ficam assinaladas na última coluna.
* O que não se conseguiu ler aparece numa segunda folha, «Avisos», com o motivo.
* Propõe um **novo nome** para cada ficheiro, no modelo
  `NIF do emitente - mês.ano - tipo - últimos 7 caracteres do n.º do documento - total`
  (por exemplo `501476180 - 09.2026 - FT - 2650185 - 48,8`): só os caracteres que um nome
  de ficheiro não aceita (`\ / : * ? " < > |`) viram «.»; se faltarem, põem-se zeros à frente. A proposta aparece numa
  coluna da pré-visualização e do Excel, e o botão «Ficheiros renomeados (ZIP)» descarrega
  cópias dos originais já com o nome novo (os originais não se alteram). Nada fica de fora: os
  ficheiros sem QR legível saem com «QR ILEGÍVEL - » à frente do nome original, e os que
  têm várias faturas ou dados em falta com «VÁRIAS FATURAS - » ou «DADOS INCOMPLETOS - ».
* **Adquirente diferente**: o NIF de adquirente mais frequente é o do cliente; as faturas com
  outro NIF ficam a âmbar com ⚠ na pré-visualização, contam-se no resumo e têm a coluna
  «Outro adquirente» no Excel.
* **PDF longos**: mostra «página X de N» e tem botão **Cancelar** (pára entre páginas; o
  ficheiro a meio não conta; se não se leu nada, fica tudo como estava). As páginas sem
  nenhuma imagem não passam pela limpeza pesada, porque não podem ter um QR digitalizado.
* Leitor: **ZXing-C++ em WebAssembly** (`vendor/zxing-reader.js` + `vendor/zxing_reader.wasm`),
  com várias tentativas por página (150 ppp e, só se falhar, 300 ppp). Se o ZXing não
  carregar, lê com o leitor do navegador (BarcodeDetector) ou com `vendor/jsQR.js`. O QR não traz o nome do fornecedor nem as linhas da fatura.

### Conversões
* **PDF → Excel** — extrai o texto com as posições reais e deteta as colunas pelas
  coordenadas. Antes de exportar mostra uma pré-visualização **editável**: dá para
  corrigir células e excluir linhas. Converte números e datas para valores a sério.
* **PDF → Word** — o mesmo texto, exportado como `.docx` editável; as páginas
  reconhecidas como tabela saem como tabela.
* **Excel ou CSV → PDF** — tabelas paginadas com o cabeçalho repetido em todas as
  páginas, orientação e tamanho de folha à escolha, números alinhados à direita.
  Os CSV são descodificados explicitamente (UTF-8 com recurso a Windows-1252), para
  os acentos não saírem trocados.
* **Word → PDF** — parágrafos, títulos, listas, negrito, itálico e tabelas simples.

### Utilidades
* **Comprimir (forte)** — converte cada página em imagem e mostra o tamanho antes e
  depois. Dois modos: **preto e branco** (300 ppp com compressão fax CCITT G4, o mais
  leve para documentos de texto, tabelas e declarações: um PDF de 9,4 MB ficou em
  2,7 MB; cores e cinzentos perdem-se) e **cor (JPEG)**, com controlo de qualidade e
  resolução. Avisa em letra bem visível
  que o resultado deixa de ter texto; se o ficheiro ficar maior do que o original,
  diz-o e recomenda ficar com o original.
* **Marca de água** — texto em diagonal, com tamanho, opacidade, inclinação e cor.
* **Numerar páginas** — seis posições, três formatos, número inicial à escolha.
* **Dados do ficheiro** — mostra título, autor, assunto, palavras-chave, programa
  criador e datas, e grava uma cópia sem nada disso.

---

## O que **não** faz, e porquê

Nada de funções a meio gás. Estas ficaram deliberadamente de fora:

* **Não reescreve o texto de um PDF como um processador de texto.** Trocar texto
  existente é tapar o antigo com a cor do fundo e desenhar o novo por cima, por isso só
  é oferecido quando o fundo daquele parágrafo é liso: sobre uma imagem ou um degradado
  ficaria uma mancha, e nesse caso o editor recusa e explica porquê. O texto seguinte
  também não reflui — o que se escreve fica dentro da caixa do parágrafo, e se passar
  para fora o aviso aparece.
* **Não reutiliza a letra original.** Os PDF trazem as fontes incorporadas em
  subconjunto, só com os caracteres que já estavam na página: escrever um acento que lá
  não estava seria impossível. O DigiPDF mede a largura do texto original, escolhe entre
  as 12 fontes padrão do PDF a que mais se aproxima, e diz na lateral qual usou.
* **Não abre PDF protegidos por palavra-passe e não põe nem retira palavras-passe.**
  Fazer isto bem exige criptografia que não é seguro implementar deste lado; um
  ficheiro "protegido" mal feito dá uma falsa sensação de segurança. Quando aparece um
  PDF protegido, o DigiPDF explica-o em vez de falhar sem dizer nada.
* **Não faz reconhecimento de texto (OCR).** Num PDF digitalizado as páginas são
  imagens: não há texto para extrair. Nesse caso o DigiPDF avisa que não há nada para
  converter, em vez de devolver uma folha vazia. Se apenas algumas páginas forem
  imagens, diz quantas.
* **Não reproduz um `.docx` ao pixel.** A conversão Word → PDF é assumidamente
  aproximada e o aviso está no ecrã antes de converter: colunas, caixas de texto,
  cabeçalhos e rodapés, imagens posicionadas e tipos de letra do original não são
  reproduzidos.
* **Não abre `.doc` antigo** (só `.docx`).

Ficheiros acima de 50 MB podem esgotar a memória do navegador; o aviso aparece, mas a
tentativa é permitida.

---

## Estrutura

```
index.html                     aplicação completa, num único ficheiro
vendor/pdfjs/pdf.min.js        pdfjs-dist 6.5.438 legacy (ler e desenhar PDF; módulo, carregado com import())
vendor/pdfjs/pdf.worker.min.js pdfjs-dist 6.5.438 legacy (Web Worker)
vendor/pdfjs/wasm/             descodificadores de imagem do pdf.js (JPEG 2000, JBIG2, cor)
vendor/pdf-lib.min.js          pdf-lib   1.17.1      (construir e alterar PDF)
vendor/jszip.min.js            jszip     3.10.1      (ZIP das divisões; escrever o Excel das faturas)
vendor/xlsx.full.min.js        SheetJS   0.20.3      (ler e escrever Excel/CSV)
vendor/mammoth.browser.min.js  mammoth   1.6.0       (ler .docx)
vendor/docx.iife.js            docx      8.5.0       (escrever .docx)
vendor/zxing-reader.js         zxing-wasm 3.1.9      (leitor de QR principal, ZXing-C++)
vendor/zxing_reader.wasm       idem (WebAssembly)
vendor/jsQR.js                 jsQR      1.4.0       (leitor de QR de reserva)
vendor/instrument-sans-*.woff2 Instrument Sans (tipo de letra, OFL; licença em vendor/OFL.txt)
herramientas/recalcular-csp.*  recalcula os códigos da Content-Security-Policy (ver «Segurança»)
```

Não mudes os nomes dos ficheiros nem das pastas. Já não são precisos `vendor/pdf.min.js` nem
`vendor/pdf.worker.min.js` (pdf.js 3.11.174): podem apagar-se do repositório.

Versões fixas, servidas localmente. Nenhuma é carregada de CDN.

---

## Segurança

* **Tudo o que vem de um ficheiro é mostrado como texto** (nomes de ficheiro, texto de PDF,
  Word e Excel, conteúdo do QR). A função `t()` escapa sempre as variáveis; `tp()` devolve
  texto simples para `textContent`/`title`.
* **Content-Security-Policy** (etiqueta `<meta>` no início do `index.html`): só correm os
  scripts do próprio site e os dois blocos em linha cujo código `sha256-…` está na política;
  não há `eval`, nem scripts em atributos, nem ligações para fora do site.
* **Atenção ao alterar o `index.html`**: se mudares uma só letra dentro de um bloco
  `<script>`, o código `sha256` deixa de corresponder e a aplicação não arranca. Depois de
  qualquer alteração, abre `herramientas/recalcular-csp.html` no navegador, larga lá o
  `index.html` e descarrega o corrigido (ou corre `python herramientas/recalcular-csp.py`).
* Erros inesperados aparecem num aviso visível no fundo do ecrã; um PDF, Excel ou Word
  danificado, vazio ou protegido por palavra-passe dá uma mensagem com o nome do ficheiro.
* Bibliotecas atualizadas em 12/2026: pdf.js 6.5.438 (corrige CVE-2024-4367) e SheetJS 0.20.3
  (corrige CVE-2023-30533 e CVE-2024-22363).

---

## Publicar

O site é estático. Em GitHub Pages basta escolher o *branch* `main` e a pasta raiz.
Tem de ser servido por HTTP(S): aberto diretamente do disco (`file://`) o navegador não
deixa carregar o pdf.js (é um módulo) e a aplicação avisa que não consegue abrir PDF.

---

## Interface

Organizada por tarefas. À esquerda, uma barra lateral sempre visível com tudo o que a
ferramenta faz, agrupado em **Páginas**, **Converter**, **Faturas** e **Reduzir e marcar**;
as ferramentas que precisam de um PDF pedem-no logo, se ainda não houver nenhum aberto.
Ao centro, a folha onde se largam os ficheiros e, depois, a grelha de páginas. As ações
sobre as páginas selecionadas (rodar, mover, duplicar, extrair, eliminar) aparecem numa
barra flutuante só quando há páginas selecionadas.

Tipo de letra: **Instrument Sans** (SIL Open Font License), guardado em `vendor/`
como as bibliotecas, sem nada carregado de fora. Três idiomas: português, inglês e
espanhol, com tudo traduzido — incluindo as mensagens de erro. Dois temas, claro e
escuro. No telemóvel a lista de tarefas aparece no ecrã inicial, há uma barra de ações
fixa em baixo e alvos de toque de 40 a 46 px.

---

Digit · Investigação e Desenvolvimento
