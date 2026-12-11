#!/usr/bin/env python3
"""토픽 버전(korece_turkce_topik)의 A1–A2, B1–B2 단어를 터키어 학습용으로 뒤집어요.
사용: python3 tools/convert_topik.py ../korece_turkce_topik
결과: data/a12.js, data/b12.js, tools/convert_review.md (검수 목록)
"""
import re, sys, os, collections
SRC = sys.argv[1] if len(sys.argv) > 1 else '../korece_turkce_topik'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEVELS = [('A1-A2', 'A1–A2', 'A1–A2 · 초급', ['a12']), ('B1-B2', 'B1–B2', 'B1–B2 · 중급', ['b11', 'b12', 'b21', 'b22'])]
ROMAN = set('kimchi kimçi bulgogi hanbok soju makgeolli tteok ttok kimbap bibimbap won von taekwondo tekvando hangıl hangul hangeul chuseok çuseok seollal ondol pansori kimjang gimjang samgyeopsal tteokbokki jjajangmyeon japchae naengmyeon ramyeon ramen yut hanok hanji gayageum kimçi'.split())
KEEP_VERBS = ('있다', '없다', '되다', '하다', '나다', '들다', '듣다', '오다', '가다')

def tlow(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()

def head(g):
    g = re.sub(r'\([^)]*\)', ' ', g)
    g = re.split(r'[,;]', g)[0]
    g = g.split('/')[0]
    return re.sub(r'\s+', ' ', g).strip(' .…')

def fix_pair(k, t):
    k, t = k.strip(), re.sub(r'\s+', ' ', re.sub(r'\s*\([^)]*\)', '', t)).strip()
    if t.endswith(' olmak'):
        last = k.split()[-1] if k.split() else ''
        if not last.endswith(KEEP_VERBS):
            t = t[:-6].rstrip()
    return k, t

def load_start():
    s = open(os.path.join(ROOT, 'data', 'a1.js'), encoding='utf-8').read()
    return {tlow(re.sub('#\\d', '', l.split('|')[0])) for l in s.split('\n') if '|' in l and not l.startswith('#')}

TARGET = {'A1-A2': 1200, 'B1-B2': 1500}
# B1–B2에서 A1–A2로 옮긴 단어는 A1–A2의 같은 주제로 (터키판 A1–A2 주제 그대로)
MOVE_TO = {'사람·관계·성격': '성격과 관계 (kişilik ve ilişkiler)', '감정·심리': '감정과 기분 (duygular)', '가정·일상생활': '쇼핑과 물건 (alışveriş ve eşyalar)', '건강·의료': '몸과 건강 (vücut ve sağlık)', '음식·요리': '음식과 요리 (yemek ve mutfak)', '쇼핑·소비': '쇼핑과 물건 (alışveriş ve eşyalar)', '교육·학교': '학교와 공부 (okul ve ders)', '직장·직업': '사람과 직업 (insan ve meslek)', '문화·예술·여가': '취미와 여가 (hobi ve boş zaman)', '환경·자연·날씨': '날씨와 계절 (hava ve mevsimler)', '교통·여행·장소': '교통과 위치 (ulaşım, konum ve yön)', '자주 쓰는 동사': '자주 쓰는 동사 (sık kullanılan fiiller)', '자주 쓰는 형용사': '자주 쓰는 형용사 (sık kullanılan sıfatlar)', '부사·접속 표현': '부사, 접속사와 표현 (zarflar, bağlaçlar ve ifadeler)'}

def main():
    seen = load_start()
    review = ['# 토픽 버전 → 덩이 터키어 변환 검수 목록', '']
    built = []
    for lid, name, nameKo, files in LEVELS:
        units = collections.OrderedDict(); entry = {}; skipped = []; merged = 0
        for f in files:
            unit = '기타'
            for l in open(os.path.join(SRC, 'data', f + '.js'), encoding='utf-8').read().split('\n'):
                if l.startswith('#'):
                    unit = l[1:].strip(); continue
                if '|' not in l or l.startswith('(window') or l.lstrip().startswith(('/*', '*')):
                    continue
                p = l.split('|')
                ko = re.sub('#\\d', '', p[0]).strip(); gl = p[1].strip(); ps = p[2] if len(p) > 2 else ''
                h = head(gl); key = tlow(h)
                why = ''
                if not h: why = '뜻 없음'
                elif len(h.split()) > 5 or '...' in h or '…' in h: why = '설명문'
                elif 'Kore' in gl and not h.startswith('Kore'): why = '한국 고유'
                elif key in ROMAN or any(w in ROMAN for w in key.split()): why = '한국어 음역'
                elif re.search(r'say[aı]c', gl): why = '단위 명사'
                if why:
                    skipped.append(f'{ko} = {gl}  ({why})'); continue
                if key in seen and key not in entry:
                    skipped.append(f'{ko} = {gl}  (앞 단계에 있음: {h})'); continue
                pairs = []
                for x in ps.split(';'):
                    if '=' in x:
                        k, t = fix_pair(*x.split('=', 1))
                        if k and t: pairs.append((t, k))
                if key in entry:
                    e = entry[key]; merged += 1
                    if ko not in e['ko'] and len(e['ko']) < 4: e['ko'].append(ko)
                    for pr in pairs:
                        if len(e['pairs']) < 2 and pr not in e['pairs']: e['pairs'].append(pr)
                    continue
                e = {'tr': h, 'ko': [ko], 'pairs': pairs[:2]}
                entry[key] = e; seen.add(key)
                units.setdefault(unit, []).append(e)
        built.append([lid, name, nameKo, units, skipped, merged])
    # 분량 맞추기: A1–A2 1200, B1–B2 1500
    A, B = built[0], built[1]
    cnt = lambda u: sum(len(v) for v in u.values())
    need = TARGET['A1-A2'] - cnt(A[3])
    if need > 0:
        for u, ws in list(B[3].items()):
            for e in list(ws):
                if need <= 0: break
                if ' ' not in e['tr'] and len(e['tr']) <= 10:
                    ws.remove(e); A[3].setdefault(MOVE_TO.get(u.split(' (')[0].rstrip(' 0123456789'), u), []).append(e); need -= 1
            if need <= 0: break
        B[3] = collections.OrderedDict((k, v) for k, v in B[3].items() if v)
    for L in built:
        extra = cnt(L[3]) - TARGET[L[0]]
        if extra > 0:
            allw = sorted([(len(e['tr'].split()), len(e['tr']), u, e) for u, ws in L[3].items() for e in ws], key=lambda x: (-x[0], -x[1]))
            for _, _, u, e in allw[:extra]:
                L[3][u].remove(e); L[4].append(f"{', '.join(e['ko'])} = {e['tr']}  (분량 조정)")
            L[3] = collections.OrderedDict((k, v) for k, v in L[3].items() if v)
    for lid, name, nameKo, units, skipped, merged in built:
        out = []
        for u, ws in units.items():
            n = 1 if lid == 'A1-A2' else -(-len(ws) // 50); size = -(-len(ws) // n)
            for i in range(n):
                part = ws[i * size:(i + 1) * size]
                if not part: continue
                nm = u if n == 1 else (u.replace(' (', f' {i+1} (', 1) if ' (' in u else f'{u} {i+1}')
                out.append('#' + nm)
                for e in part:
                    ps = ';'.join(f'{t}={k}' for t, k in e['pairs'])
                    out.append(f"{e['tr']}|{', '.join(e['ko'])}|{ps}")
        fn = {'A1-A2': 'a12', 'B1-B2': 'b12'}[lid]
        body = '\n'.join(out).replace('`', "'").replace('${', '$ {')
        js = (f"/* © 2026 JINDAM LANGUAGE LAB (WONJU) · 무단 복제·재배포 금지 */\n"
              f"/* 덩이 터키어 · {name} (토픽 버전 단어를 뒤집어 만듦: tools/convert_topik.py) */\n"
              f"(window.LEVELS=window.LEVELS||[]).push({{id:'{lid}',name:'{name}',nameKo:'{nameKo}',text:`\n{body}\n`}});\n")
        open(os.path.join(ROOT, 'data', fn + '.js'), 'w', encoding='utf-8').write(js)
        cnt = sum(len(v) for v in units.values())
        print(lid, '단어', cnt, '합침', merged, '뺌', len(skipped))
        review += [f'## {name}: 단어 {cnt}개 · 같은 터키어 합침 {merged}건 · 뺀 것 {len(skipped)}개', '', '### 뺀 단어', ''] + ['- ' + s for s in skipped] + ['']
    open(os.path.join(ROOT, 'tools', 'convert_review.md'), 'w', encoding='utf-8').write('\n'.join(review))

main()
