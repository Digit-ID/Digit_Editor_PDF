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
converter para Excel e Word, converter Word para PDF) o navegador faz exactamente 8
pedidos, todos ao próprio site: o `index.html` e os 7 ficheiros de `vendor/`.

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
  `NIF do emitente - mês.ano - tipo - últimos 5 caracteres do n.º do documento - total`
  (por exemplo `501476180 - 09.2026 - FT - 50185 - 48,8`): o que não for dígito nos 5
  caracteres vira «.» e, se faltarem, põem-se zeros à frente. A proposta aparece numa
  coluna da pré-visualização e do Excel, e o botão «Ficheiros renomeados (ZIP)» descarrega
  cópias dos originais já com o nome novo (os originais não se alteram). Nada fica de fora: os
  ficheiros sem QR legível saem com «QR ILEGÍVEL - » à frente do nome original, e os que
  têm várias faturas ou dados em falta com «VÁRIAS FATURAS - » ou «DADOS INCOMPLETOS - ».
* Precisa do ficheiro `vendor/jsQR.js` (jsQR 1.4.0, Apache-2.0), guardado no site como
  as outras bibliotecas. O QR não traz o nome do fornecedor nem as linhas da fatura.
* A folha de Excel vem **agrupada por espaço fiscal** (Continente, Madeira e Açores),
  com cabeçalhos em linguagem normal em vez dos códigos do QR, cores por região, moeda e
  data formatadas, painel fixo e filtro. Traz ainda uma folha **Legenda** que explica os
  três espaços fiscais e o que é cada campo. O ficheiro .xlsx é construído à mão em OOXML
  e empacotado com o JSZip (já usado nas divisões), para ter cores e formato sem depender
  de bibliotecas que não os gravam.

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
vendor/pdf.min.js              pdfjs-dist 3.11.174   (ler e desenhar PDF)
vendor/pdf.worker.min.js       pdfjs-dist 3.11.174   (Web Worker real)
vendor/pdf-lib.min.js          pdf-lib   1.17.1      (construir e alterar PDF)
vendor/jszip.min.js            jszip     3.10.1      (ZIP das divisões)
vendor/xlsx.full.min.js        xlsx      0.18.5      (ler e escrever Excel/CSV)
vendor/mammoth.browser.min.js  mammoth   1.6.0       (ler .docx)
vendor/docx.iife.js            docx      8.5.0       (escrever .docx)
vendor/jsQR.js                 jsQR      1.4.0       (ler códigos QR)
vendor/instrument-sans-*.woff2 Instrument Sans (tipo de letra, OFL; licença em vendor/OFL.txt)
```

Versões fixas, servidas localmente. Nenhuma é carregada de CDN.

---

## Publicar

O site é estático. Em GitHub Pages basta escolher o *branch* `main` e a pasta raiz.
Tem de ser servido por HTTP(S) — abrir o `index.html` diretamente do disco
(`file://`) também funciona, mas o navegador bloqueia o Web Worker do pdf.js e tudo
corre mais devagar, na linha principal.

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
