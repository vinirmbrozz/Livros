# Tradução de *Triboulet* (Michel Zévaco) — briefing para cada lote

Obra de 1901, autor morto em 1918: **domínio público**. Arquivo-fonte fornecido pelo usuário (edição gratuita da Bibliothèque électronique du Québec).

O usuário é brasileiro e está **aprendendo francês lendo o original e a tradução lado a lado**, em duas janelas. Por isso a tradução reproduz o PDF francês **página por página**: a página 300 traduzida contém exatamente o que está na página 300 do original. Os capítulos I–XX já estão prontos; você continua no mesmo padrão.

Todos os caminhos abaixo são relativos ao diretório de trabalho (scratchpad):
`C:\Users\mbroz\AppData\Local\Temp\claude\2bd5e202bc453f7f\6eb0f585-7088-45a6-b494-a0e6a7baea87\scratchpad`

## Arquivos

- `frall.txt` — texto do original (pdftotext -layout). Páginas separadas por `\f`; a página impressa *n* é `open('frall.txt',encoding='utf-8').read().split('\f')[n-1]` (o número no pé confirma). Para ler um intervalo, use Python com `sys.stdout.reconfigure(encoding='utf-8')`.
- `exemplo_p20.py` — capítulo XX já traduzido: **modelo de formato e de estilo**. Leia-o junto com as páginas 240–245 do `frall.txt` antes de começar.
- `render.py` (motor) e `check.py` (verificador) — **não edite**.

## Formato de saída

Arquivos `tNNN.py` (NNN = primeira página do arquivo), **15 a 25 páginas cada**, criados com a ferramenta **Write** (nunca heredoc do bash: aspas e apóstrofos quebram o shell):

```python
# -*- coding: utf-8 -*-
P = [
(262, "XXI", "Frei Lubin e frei Thibaut", [
 ('p', "Na mesma noite em que ..."),
 ('ps', "Aquele que estava sentado não era outro senão o venerável ... Os outros dois eram dois vulgares monges, dos quais"),
]),
(263, None, None, [
 ('c', "um se chamava Thibaut e o outro Lubin. ..."),
 ('p', "..."),
]),
]
```

Tipos de bloco:

| tipo | uso |
|---|---|
| `'p'` | parágrafo que começa nesta página (1ª linha recuada) |
| `'ps'` | parágrafo que começa nesta página e **continua na próxima** — só como último bloco do corpo |
| `'c'` | continuação de parágrafo vindo da página anterior (sem recuo) — só como primeiro bloco |
| `'sep'` | separador `*` centrado (texto `""`) |
| `'ctr'` | uma linha centralizada (folha de rosto, sobrescrito, fecho do livro) — um bloco por linha |
| `'blank'` | linha em branco extra entre linhas centralizadas (texto `""`) |
| `'foot'` | nota de rodapé — **sempre o último bloco**; texto começa com `"¹ "`. No corpo, ponha `¹` (U+00B9) colado onde o francês tem o `1` colado à palavra (`espagnol1.` → `espanhol¹.`) |

Use aspas duplas nas strings Python (o texto usa `« »` e `’`, então não há conflito).

## Regras de página (o essencial)

1. **Quebra de página idêntica à do original.** Se o francês corta um parágrafo no meio (até no meio da frase), corte no ponto equivalente do português: a página termina em `'ps'` e a seguinte começa com `'c'`. Nunca mova texto de uma página para outra.
2. No `frall.txt`, linha começando com 3 espaços = início de parágrafo; linha sem recuo = continuação. Se a 1ª linha da página não tem recuo, a página começa com `'c'`. Diálogos (`   – ...`) são parágrafos.
3. Página de abertura de capítulo: tupla com o algarismo romano e o **título da lista abaixo**; as duas primeiras linhas da página no `frall.txt` são o cabeçalho, não texto.
4. O português sai ~5–10% mais longo; o motor comprime a entrelinha até caber. Se o corpo cair abaixo de 17,5 pt o `check.py` acusa ERRO: enxugue aquela página (construções mais curtas, **sem omitir conteúdo**).
5. Casos especiais conhecidos: p. 267 (folha de rosto falsa de um livro — linhas `'ctr'`), p. 844 (sobrescrito de carta — `'ctr'`), p. 873 (última página: texto + `'blank'` + `'ctr'` "O romance tem continuação em:" + `'ctr'` "A Corte dos Milagres."). Notas de rodapé no original: p. 308, 364, 386, 506, 534, 537, 539, 678, 776, 781, 785.

## Estilo de tradução

- **Fiel e próximo da estrutura da frase francesa** (é para leitura paralela), mas em português natural e literário. Não resuma, não omita, não acrescente. Mantenha reticências, exclamações, travessões e a ordem das ideias.
- Ortografia do Brasil.
- **vous → vós** com verbos na 2ª pessoa do plural ("Estais salva, senhora", "lembrai-vos", "Vosso nome?"); **tu → tu**. Nunca "você".
- Colocação pronominal literária, como no exemplo: "chamou-o", "Juro-vos", "queixar-me-ei", "dir-se-ia".
- Pontuação: travessão de diálogo `–` (U+2013) igual ao original; aspas `« »`; apóstrofo tipográfico `’` (d’Étampes, d’Essé). **Remova** os espaços franceses antes de `! ? ; :` e dentro de `« »`.
- Só caracteres do Windows-1252 (o check acusa os outros).
- Falsos amigos: `attendre` = esperar, `rester` = ficar, `prétendre` = afirmar, `assister à` = presenciar, `sauvage` = selvagem, `large` = largo, `entendre` = ouvir, `apercevoir` = avistar.

## Glossário fixo (já usado nos capítulos I–XX — siga à risca)

**Nomes mantidos em francês:** Triboulet, Manfred, Lanthenay, Gillette (Chantelys), Madeleine Ferron / Ferron, Étienne Dolet (mestre Dolet), Julie, Avette, Monclar (o conde de Monclar), Bervieux, Montgomery, Essé / d’Essé, Sansac, La Châtaigneraie, Jarnac, Saint-Trailles, Lézignan, Bassignac, Spadacape, Ragastens (o cavaleiro de Ragastens), Tricot, Fanfare, Cocardère, Landry-Cul-de-Lampe, Grégoire (mestre Grégoire, madame Grégoire), Margentine (Margentine, a Louca), **Diane de Poitiers** (Diane, não Diana), Anne de Pisseleu, duquesa d’Étampes, Rabelais (mestre François Rabelais), Marot, Thibaut e Lubin (**frei Thibaut, frei Lubin**).

**Traduzidos:** Francisco I, Henrique (o delfim), Catarina de Médicis, Inácio de Loyola (o padre Inácio; `vénérable père` → venerável padre), Béatrix → **Beatriz** (a princesa Beatriz), Calvin → Calvino, Alexandre Bórgia, Gargântua, Pantagruel, Rolando, la Gypsie → **a Gípsia**, Bastille → Bastilha, Seine → Sena.

**Lugares:** Louvre, Paris, Fontainebleau, Montfaucon, Conciergerie, Châtelet, Sorbonne, Saint-Germain-l’Auxerrois (mantidos); `rue X` → rua X (rua Saint-Denis, rua des Canettes); porta Saint-Denis; recinto do Trahoir; **recinto das Tulherias**; Corte dos Milagres; a Universidade; **estalagem da Devinière**.

**Vocabulário:**
`grand prévôt` → grande preboste · `gueux` → maltrapilho · `truand` → vagabundo · `argot`/`argotier(s)` → argot / argotier(s) (mantidos; "reino de argot") · `roi de Thunes` → rei de Thunes · `francs-mitoux` (mantido) · `Égyptiens` → Egípcios · `bohémien(ne)` → boêmio(a) · `ribaude` → ribalda · `reître` → reitre · `guet` → ronda · `gibet` → forca · `charnier` → ossuário · `sbires` → esbirros · `rapière` → rapieira · `enclos` → recinto · `marotte` → cetro de bufão · `grelots` → guizos · `livrée` → libré · `massiers` → maceiros · `hallebardiers` → alabardeiros · `bourreau` → carrasco · `bouffon` → bufão · `gentilhomme` → fidalgo · `seigneur` → senhor · `chevalier` → cavaleiro · `comte` → conde · `duc/duchesse` → duque/duquesa · `connétable` → condestável · `page` → pajem · `sergent` → sargento · `capitaine des gardes` → capitão da guarda · `hôtel` (residência nobre) → palacete · `auberge` → estalagem · `taverne` → taverna · `cabaret` → taberna · `frère` (monge) → frei; `mes frères` → meus irmãos · `moine` → monge · `écu` → escudo (`écu à la salamandre` → escudo da salamandra) · `livre` (moeda) → libra · `pistole` → pistola · `sou` → soldo · `Ordre de Jésus` → Ordem de Jesus · `Ranz des vaches` → Ranz des vaches (nome da melodia suíça, mantido).

**Tratamentos:** `Sire` → sire (Sire no início de frase) · `Votre Majesté` → Vossa Majestade · `Monseigneur` → monsenhor · `Madame` vocativo → senhora; `madame` + nome/título → madame (madame Diane, madame a duquesa) · `mademoiselle` → senhorita · `M. de X` / `monsieur de X` → o senhor de X · `messire` → messire · `maître` → mestre.

**Juramentos mantidos em francês:** *Pardieu*, *Ventrebleu*, *Corbleu*, *Mordieu*, *Noel!* (aclamação). Traduzidos: `Jour de Dieu` → Dia de Deus · `Morbleu` → Com mil diabos · `Mon Dieu` → Meu Deus.

**Trocadilhos:** quando houver jogo de palavras, procure um equivalente que preserve o mecanismo (exemplo já feito: `la mûre / la blette / l’ablette` → "a madura / a passada / a pescada"). Se for impossível, traduza o sentido e registre no relatório.

## Títulos dos capítulos (use exatamente)

XXI Frei Lubin e frei Thibaut · XXII A beleza de Madeleine Ferron · XXIII Um livro vale outro · XXIV A pequena duquesa · XXV Triboulet · XXVI A duquesa d’Étampes · XXVII Margentine, a Louca · XXVIII O Ranz des vaches · XXIX A taverna à beira d’água · XXX Amores impossíveis · XXXI Rabelais · XXXII Uma voz chamava Manfred · XXXIII Quem chamara Manfred? · XXXIV O senhor de Monclar em casa e na casa do rei · XXXV Na casa de Étienne Dolet · XXXVI Amanhã!... · XXXVII O pai · XXXVIII Montgomery · XXXIX Buscas · XL A princesa Beatriz · XLI A visita de Ragastens ao grande preboste · XLII Em que casa se refugiou Ragastens · XLIII A Conciergerie · XLIV Deixai passar... · XLV Espanto de mestre Grégoire · XLVI As consequências desta aventura · XLVII Entrevista · XLVIII Tentativa · XLIX Um capricho de Francisco I · L Tricot se revela · LI Batalha · LII O veneno · LIII O recinto das Tulherias · LIV Diane de Poitiers · LV Aparição

## Gênero das personagens (o francês às vezes não marca)

Masculino: Triboulet, Manfred, Lanthenay, Dolet, Ferron, Monclar, Loyola, Francisco I, Henrique, Ragastens, Spadacape, Rabelais, Fanfare, Cocardère, Thibaut, Lubin, mestre Grégoire, Bervieux, Montgomery, Essé, Sansac, La Châtaigneraie, Jarnac. Feminino: Gillette, Avette, Julie (madame Dolet), Madeleine Ferron, Margentine, a Gípsia, a princesa Beatriz (mulher de Ragastens), Diane de Poitiers, a duquesa d’Étampes, Catarina de Médicis. Se tiver dúvida sobre quem fala ou o gênero de alguém, leia páginas anteriores do `frall.txt` (pode ler o livro inteiro para contexto; só não traduza fora do seu intervalo).

## Processo

1. Leia `exemplo_p20.py` e as páginas 240–245 do `frall.txt` para calibrar estilo e formato.
2. Para cada arquivo de 15–25 páginas: leia as páginas francesas, escreva o `tNNN.py` com Write, rode
   `cd <scratchpad> && python check.py INICIO FIM tNNN` e corrija **todo ERRO**. Avalie os AVISOs: diferença na contagem de parágrafos quase sempre é erro seu (parágrafo fundido ou partido); "palavra francesa solta" pode ser falso positivo (nomes próprios) ou trecho esquecido.
3. No fim, rode o check sobre o **seu intervalo inteiro com todos os seus arquivos** (`python check.py INI FIM t262 t280 ...`) e garanta que termina em `OK`.
4. Não edite `render.py`, `check.py`, `frall.txt`, `exemplo_p20.py` nem arquivos de outros lotes; não crie arquivos fora do scratchpad; não monte o PDF final.

## Relatório final (curto, em português)

- Arquivos criados e intervalo; última linha do check final.
- Decisões que afetam a consistência com outros lotes: termos novos recorrentes que você fixou (`fr → pt`), apelidos, juramentos, trocadilhos resolvidos, notas de rodapé, erros/esquisitices do original e como tratou.
- Nada de resumo da história.
