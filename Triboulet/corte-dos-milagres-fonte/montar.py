# -*- coding: utf-8 -*-
"""Monta o PDF espelhado: pagina N em portugues = pagina N do original frances (612x792, Arial 15/16,5)."""
import glob, io, json, os, re, sys
import pdfplumber, pypdf
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth as SW
from reportlab.pdfbase.ttfonts import TTFont
from conferir import carregar, CAPS
sys.stdout.reconfigure(encoding='utf-8')
SRC = glob.glob('../La Cour des miracles*.pdf')[0]
OUT = '../Zevaco-A-Corte-dos-Milagres-PT.pdf'
F = 'C:/Windows/Fonts/'
for n, f in (('A', 'arial'), ('AB', 'arialbd'), ('AI', 'ariali'), ('T', 'times'), ('TB', 'timesbd')):
    pdfmetrics.registerFont(TTFont(n, F + f + '.ttf'))
W, H, L, R, IND, FS, LEAD, NB = 612, 792, 77.0, 535.0, 15.0, 15.0, 16.5, '\u00a0'
CX = (L + IND + R) / 2
Y0, Y0C, YMAX = 84.6, 236.9, 733.0      # linhas de base (a partir do topo); YMAX = ultima linha de base admitida
GRAY = 0.4667

def palavras(t):
    """Palavras como listas de trechos (fonte, texto); * alterna o italico, [n] vira nota sobrescrita."""
    t = re.sub(r'^– ', '–' + NB, t)
    t = re.sub(r'\b(Francisco|Henrique|Luís|Carlos|Jaime) ([IVX]+)\b', lambda m: m[1] + NB + m[2], t)
    ws, cur, it = [], [], False
    for tok in re.split(r'(\*|\[\d\]| )', t):
        if not tok: continue
        if tok == '*': it = not it
        elif tok == ' ':
            if cur: ws.append(cur); cur = []
        elif re.fullmatch(r'\[\d\]', tok): cur.append(('N', tok))
        else: cur.append(('AI' if it else 'A', tok))
    if cur: ws.append(cur)
    return ws

def larg(w, fs): return sum(SW(t, 'A' if f == 'N' else f, fs * .58 if f == 'N' else fs) for f, t in w)

def quebrar(ws, fs, ind):
    out, cur, x, av, sp = [], [], 0, R - L - ind, SW(' ', 'A', fs)
    for w in ws:
        lw = larg(w, fs)
        if cur and x + sp + lw > av + .01: out.append(cur); cur, x, av = [], 0, R - L
        x += (sp if cur else 0) + lw; cur.append(w)
    return out + [cur]

def compor(blocks, segue, y0, fs, lead):
    out, y = [], y0
    for i, (k, t) in enumerate(blocks):
        if t == '…': out.append(('sep', y, None, 0)); y += lead; continue
        if k == 'x': out.append(('ctr', y, palavras(t), 0)); y += lead; continue
        ind = IND if k == 'p' else 0
        ls = quebrar(palavras(t), fs, ind)
        for j, l in enumerate(ls):
            ult = j == len(ls) - 1
            x = L + (ind if j == 0 else 0)
            jus = not ult
            if ult and segue and i == len(blocks) - 1:
                nat = sum(larg(w, fs) for w in l) + SW(' ', 'A', fs) * (len(l) - 1)
                jus = nat > .82 * (R - x)
            out.append((x, y, l, jus)); y += lead
    return out, y - lead

def desenhar(c, lines, fs):
    for x, y, l, jus in lines:
        if x == 'sep':
            c.setFont('A', fs); c.drawCentredString(CX, H - y, '… … … … … … .'); continue
        sp = SW(' ', 'A', fs); tot = sum(larg(w, fs) for w in l)
        if x == 'ctr': x = CX - (tot + sp * (len(l) - 1)) / 2
        elif jus and len(l) > 1: sp = (R - x - tot) / (len(l) - 1)
        for w in l:
            for f, t in w:
                if f == 'N':
                    s = fs * .58; c.setFont('A', s); c.drawString(x, H - y + 5.4, t); dx = SW(t, 'A', s)
                    c.linkAbsolute('', 'nota' + t[1], (x, H - y, x + dx, H - y + 12)); x += dx
                else: c.setFont(f, fs); c.drawString(x, H - y, t); x += SW(t, f, fs)
            x += sp

def caixa(c, n, titulo):
    c.setLineWidth(.75); c.rect(77.6, H - 166.1, 456.8, 45.7)
    c.setFillGray(1)
    c.rect(72, H - 179.2, 107.2, 30, stroke=0, fill=1)
    c.rect(179.2, H - (180.7 if n < 10 else 140.2), 39 if n < 10 else 33.8, 70.5 if n < 10 else 30, stroke=0, fill=1)
    c.setFillGray(0); c.setFont('A', 25); c.drawString(75.5, H - 170.4, 'Capítulo')
    if n < 10: c.setFont('A', 70.5); c.drawString(179.4, H - 166, str(n))
    else: c.setFont('A', 30); c.drawString(179.4, H - 134, str(n))
    ls = [[]]                                                          # titulo, em duas linhas se preciso
    for w in titulo.upper().split():
        if ls[-1] and SW(' '.join(ls[-1] + [w]), 'AB', 21.25) > R - L: ls.append([])
        ls[-1].append(w)
    c.setFont('AB', 21.25)
    for i, l in enumerate(ls): c.drawString(77, H - 200 - i * 25.5, ' '.join(l))
    return 25.5 * (len(ls) - 1)

def texto(c, t, y, x=L, av=R - L, just=False, fs=FS, lead=LEAD):
    ws, l, ls = t.split(' '), [], []
    for w in ws:
        if l and SW(' '.join(l + [w]), 'A', fs) > av - (IND if just and not ls else 0): ls.append(l); l = []
        l.append(w)
    ls.append(l)
    for j, l in enumerate(ls):
        xx = x + (IND if just and j == 0 else 0); c.setFont('A', fs)
        if just and j < len(ls) - 1:
            sp = (x + av - xx - sum(SW(w, 'A', fs) for w in l)) / (len(l) - 1)
            for w in l: c.drawString(xx, H - y, w); xx += SW(w, 'A', fs) + sp
        else: c.drawString(xx, H - y, ' '.join(l))
        y += lead
    return y

BIO = ('Zévaco instala-se em Paris à sua saída do exército, em 1888. Torna-se jornalista, depois secretário de redação de L’Egalité, dirigido pelo socialista revolucionário Jules Roques. Apresenta-se sem sucesso às eleições legislativas de 1889 pela Liga socialista de Roques: nessa época trava conhecimento com Louise Michel e cruza também com Aristide Bruant e Séverine. Passará várias temporadas na prisão Sainte-Pélagie por artigos libertários, em pleno período de atentados anarquistas. É condenado em 6 de outubro de 1892 pelo tribunal criminal do Sena por ter declarado numa reunião pública em Paris: «Os burgueses nos matam pela fome; roubemos, matemos, dinamitemos, todos os meios são bons para nos livrarmos desta podridão.» Abandona o jornalismo político em 1900, depois de ter tentado defender Alfred Dreyfus. Ao mesmo tempo, a sua volta ao romance-folhetim com Borgia! em 1900, publicado no jornal de Jean Jaurès, La Petite République socialiste, é coroada de sucesso. Zévaco escreve mais de 1 400 folhetins (entre eles, a partir de 1903, os 262 de La Fausta, que põe em cena o cavaleiro de Pardaillan) para o jornal de Jaurès, até dezembro de 1905, época em que passa para o Matin, do qual se torna o folhetinista titular com Gaston Leroux. Entre 1906 e 1918, Le Matin publica em folhetins nove romances de Zévaco. Antes e depois da sua morte aparecem dez volumes das aventuras de Pardaillan pai e filho. Como a guerra se aproximasse de Pierrefonds, a família Zévaco instala-se um pouco mais ao abrigo em Eaubonne (Val d’Oise) em 1917. Morre em agosto de 1918, sem dúvida de um câncer. Fonte: Wikipedia')
LIVROS = [('Borgia!', 1906), ('La Marquise de Pompadour', 1899), ('Nostradamus', 1909), ('Les Amants de Venise', 1909), ('Le Pont des soupirs', 1909), ('Les Pardaillan', 1907), ('Triboulet', 1910), ('L’épopée d’amour', 1907), ('Le Fils de Pardaillan', 1916), ('Fausta Vaincue', 1908)]
NOTAS = ['A maior parte dos historiadores situa a data da condenação de Dolet no mês de agosto. Alguns a situam no mês de janeiro e, embora essa opinião seja a menos acreditada, nós a adotamos de preferência, em razão de certos indícios.',
         'Loyola faz aqui um atroz trocadilho: dolet, em latim, significa: geme, lamenta, – Dolet pia turba dolet quer dizer, pois: a multidão piedosa lamenta Dolet.',
         'Mas o próprio Dolet não lamenta Dolet.',
         'Tal como um cadáver.',
         'Sic: «fussent» teria sido mais apropriado. (Nota do corretor – ELG.)']

def main():
    E = {p['pdf']: p for p in json.load(open('estrutura.json', encoding='utf-8'))}
    P = carregar(); buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H))
    rd = pypdf.PdfReader(SRC)
    c.showPage()                                                       # 1: capa do original
    logo = rd.pages[1].images[0].image.convert('RGBA')
    c.drawImage(ImageReader(logo), 77, H - 133, 140, 52, mask='auto')  # 2: rosto
    c.setFont('TB', 16.87); c.drawCentredString(W / 2, H - 232.4, 'A Corte dos Milagres')
    c.setFont('TB', 11.25); c.drawCentredString(W / 2, H - 258.6, 'Michel Zévaco')
    for y, a, b in ((362.2, 'Publicação:', '1910'), (375, 'Categoria(s):', 'Ficção, Ação & Aventura'), (387.7, 'Fonte:', 'http://www.ebooksgratuits.com')):
        c.setFont('TB', 11.25); c.drawString(77, H - y, a); x = 77 + SW(a + ' ', 'TB', 11.25); c.setFont('T', 11.25); c.drawString(x, H - y, b)
    c.showPage()
    c.setFont('AB', 15); c.drawString(L, H - Y0, 'Sobre Zévaco:')      # 3: biografia
    y = texto(c, BIO, Y0 + LEAD, just=True) + 23
    c.setFont('AB', 15); c.drawString(L, H - y, 'Disponível na Feedbooks, de Zévaco:'); y += 31.5
    for t, a in LIVROS:
        c.circle(96.4, H - y + 3.6, 1.9, stroke=0, fill=1); c.setFont('AI', 15); c.drawString(107, H - y, t)
        x = 107 + SW(t + ' ', 'AI', 15); c.setFont('A', 15); c.drawString(x, H - y, f'({a})'); y += LEAD
    print('pagina 3 termina em', y - LEAD); c.showPage()
    def rot(a, b, y):                                                  # 4: direitos
        c.setFont('AB', 15); c.drawString(L, H - y, a); w = SW(a + ' ', 'AB', 15); ws = b.split(' '); l = []
        while ws and SW(' '.join(l + ws[:1]), 'A', 15) <= R - L - w: l.append(ws.pop(0))
        c.setFont('A', 15); c.drawString(L + w, H - y, ' '.join(l)); y += LEAD
        return texto(c, ' '.join(ws), y) if ws else y
    y = rot('Direitos autorais:', 'Esta obra está disponível nos países em que os direitos autorais duram a vida do autor + 70 anos e nos EUA.', 107.9)
    y = rot('Nota:', 'Este livro vos é oferecido pela Feedbooks.', y + 22.5)
    y = texto(c, 'http://www.feedbooks.com', y); texto(c, 'Destina-se a um uso estritamente pessoal e não pode em caso algum ser vendido.', y); c.showPage()
    aperto, tit = [], []
    for n in range(5, 371):
        e, p = E[n], P[n]; nx = E.get(n + 1)
        segue = bool(n < 370 and nx['blocks'] and nx['blocks'][0][0] == 'c' and not nx['chap'])
        bl = [(k, t) for (k, _), t in zip(e['blocks'], p['blocks'])]
        if e['chap']:
            k = int(e['chap']); c.bookmarkPage(f'c{k}'); c.addOutlineEntry(f'{k}. {p["title"]}', f'c{k}', 0)
            dy = caixa(c, k, p['title'])
            if dy: tit.append(k)
        y0 = Y0C + dy if e['chap'] else Y0
        fs, lead = FS, LEAD
        ls, fim = compor(bl, segue, y0, fs, lead)
        while fim > YMAX:
            lead -= .05
            if lead < fs * 1.06: fs -= .05; lead = fs * 1.06
            ls, fim = compor(bl, segue, y0, fs, lead)
        if lead < LEAD: aperto.append((n, round(fs, 2), round(lead, 2)))
        desenhar(c, ls, fs); c.showPage()
    c.showPage()                                                       # 371: pagina final do original
    c.bookmarkPage('notas'); c.addOutlineEntry('Notas', 'notas', 0); y = Y0   # 372
    for i, t in enumerate(NOTAS, 1):
        c.bookmarkHorizontal(f'nota{i}', 0, H - y + 14); m = f'[{i}]'; w = SW(m, 'A', 15)
        c.setFillGray(GRAY); c.setFont('A', 15); c.drawString(L, H - y, m); c.rect(L, H - y - 2.6, w, 1.2, stroke=0, fill=1); c.setFillGray(0)
        ws, l = t.split(' '), []
        while ws and SW(' ' + ' '.join(l + ws[:1]), 'A', 15) <= R - L - w: l.append(ws.pop(0))
        c.drawString(L + w, H - y, ' ' + ' '.join(l)); y += LEAD
        if ws: y = texto(c, ' '.join(ws), y)
        y += 7.5
    c.showPage(); c.save()
    nv = pypdf.PdfReader(buf); w = pypdf.PdfWriter(clone_from=nv)
    for i in (0, 370): w.pages[i].merge_page(rd.pages[i])
    for pg in w.pages: pg.compress_content_streams()
    w.add_metadata({'/Title': 'A Corte dos Milagres', '/Author': 'Michel Zévaco', '/Subject': 'Tradução para o português, espelhada página a página com La Cour des miracles (1910)'})
    w.page_mode = '/UseOutlines'; w.root_object[pypdf.generic.NameObject('/Lang')] = pypdf.generic.TextStringObject('pt-BR')
    w.write(OUT)
    print('paginas', len(w.pages), 'apertadas', len(aperto), aperto); print('titulos em 2 linhas', tit, os.path.getsize(OUT) // 1024, 'KB')

if __name__ == '__main__': main()
