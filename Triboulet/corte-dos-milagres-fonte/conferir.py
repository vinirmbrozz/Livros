# -*- coding: utf-8 -*-
"""Corrige capitulos em estrutura.json e confere pt/*.txt contra o original, pagina a pagina."""
import json, os, re, sys, glob
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CAPS = [5,18,25,40,45,53,65,72,81,91,95,98,104,107,113,118,130,143,154,161,165,175,184,197,208,220,231,239,248,258,270,281,290,301,315,323,335,343,357,360,365]
E = json.load(open('estrutura.json', encoding='utf-8'))
by = {p['pdf']: p for p in E}
for n, pg in enumerate(CAPS, 1):
    p = by[pg]; p['chap'] = str(n)
    if p['blocks'][0][0] == 'c': p['blocks'][0][0] = 'f'
for p in E:
    if p['title'] and p['pdf'] not in CAPS: print('TITULO FORA DA LISTA', p['pdf'], p['title'])
    if p['pdf'] in CAPS and not p['title']: print('CAP SEM TITULO', p['pdf'])
json.dump(E, open('estrutura.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

def carregar():
    P = {}
    for f in sorted(glob.glob('pt/*.txt')):
        cur = None
        for ln in open(f, encoding='utf-8').read().split('\n'):
            m = re.match(r'@(\d+)(?:\s*\|\s*(.*))?$', ln)
            if m:
                cur = int(m[1]); assert cur not in P, cur
                P[cur] = dict(title=(m[2] or '').strip(), blocks=[], f=f)
            elif ln.strip(): P[cur]['blocks'].append(ln.strip())
    return P

if __name__ == '__main__':
    P = carregar(); bad = 0
    ratios = []
    for p in E:
        n = p['pdf']
        if n > 370: continue
        q = P.get(n)
        if not q: print('FALTA', n); bad += 1; continue
        if bool(p['chap']) != bool(q['title']): print('TITULO', n, p['title'], '|', q['title']); bad += 1
        a, b = p['blocks'], q['blocks']
        if len(a) != len(b): print('CONTAGEM', n, q['f'], len(a), len(b)); bad += 1; continue
        for i, ((k, fr), pt) in enumerate(zip(a, b)):
            sep = not re.search(r'\w', fr)
            if sep != (pt == '…'): print('SEPARADOR', n, i, fr[:40], '|', pt[:40]); bad += 1; continue
            if sep: continue
            r = len(pt) / len(fr); ratios.append(r)
            if len(fr) > 60 and not .72 < r < 1.32 or len(fr) > 25 and not .5 < r < 1.7: print('TAMANHO', n, i, round(r, 2), '\n   ', fr[:150], '\n   ', pt[:150])
            d1, d2 = fr[0] in '–-—' or fr.startswith('*–'), pt[0] == '–'
            if d1 != d2: print('TRAVESSAO', n, i, fr[:60], '|', pt[:60])
            if fr.count('*') and not pt.count('*') or pt.count('*') % 2: print('ITALICO', n, i, fr[:90], '|', pt[:90])
            for s in '?!':
                if abs(fr.count(s) - pt.count(s)) > 0: print('PONTUACAO', s, n, i, fr[-110:], '|', pt[-110:])
            if set(re.findall(r'\[\d\]', fr)) != set(re.findall(r'\[\d\]', pt)): print('NOTA', n, i)
            nf, np = re.findall(r'\d{2,}', fr), re.findall(r'\d{2,}', pt)
            if nf != np: print('NUMERO', n, i, nf, np)
            # o fim do bloco (frase cortada) tem de bater
            ef, ep = fr.rstrip('*» ')[-1:] in '.!?…:', pt.rstrip('*» ')[-1:] in '.!?…:'
            if ef != ep: print('FIM', n, i, fr[-60:], '|', pt[-60:])
    print('paginas', len(P), 'problemas graves', bad, 'razao media', round(sum(ratios)/len(ratios), 3))
    T = '\n'.join(b for q in P.values() for b in q['blocks'] + [q['title']])
    ch = Counter(T)
    print('fora de cp1252:', [(c, ch[c]) for c in ch if c != '\n' and not c.encode('cp1252', 'ignore')])
    print('incomuns:', [(c, ch[c]) for c in sorted(ch) if ord(c) > 126 and c not in 'áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ–«»’…'], ch["'"], ch['"'], ch['-'])
    for rx, nome in ((r' [!?;:»]|« ', 'espaco frances'), (r'  ', 'espaco duplo'), (r'\b[vV]ocê', 'voce'), (r'\b(le|les|des|une|est|dans|avec|pour|mais je|qui|que je)\b', 'frances?'), (r'\bseu[s]? (?:majestade|alteza)', 'trat')):
        for n, q in P.items():
            for b in q['blocks']:
                for m in re.finditer(rx, b):
                    if nome == 'frances?' and re.search(r'[A-Z]', b[max(0, m.start()-12):m.end()+12]) : continue
                    print(nome, n, b[max(0, m.start()-30):m.end()+30])
