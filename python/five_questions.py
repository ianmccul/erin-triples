"""Identify a known list of 120 starts from the answers at five sixes.

Use Python 3.10+ with assertions. With no arguments this checks every entry
against complete examples. Use --digits 10222 or --starts plus the five
rows in the printed order. A question mark can stand for a missing entry.
"""
import argparse
import json
from itertools import combinations
from pathlib import Path
from common_sixty import COMMON, FIVE, QUESTIONS, SIX, TURNS, choose, examples, position

SHIFT = str.maketrans('23645','36452')
FIVE_ROWS = ('1236574','1364275','1645372','1452673','1523476')
TWO_BELLS = ('1236574','1325674','1452673')


def digit(x,rows):
    i, = [i for i,y in enumerate(TURNS[x]) if y in rows]
    return str(i)


def read(questions,rows):
    return ''.join(digit(x,rows) for x in questions)


def labels():
    yield 'None', '3 or 5', choose('1','000000')
    for bell in SIX:
        yield 'Bell '+bell,'7',choose(bell,'122212')
    for p in FIVE:
        for rule,tables in [('22111','27 or 30'),('22012','31'),('22002','32')]:
            yield p,tables,choose(p,rule)


def chart(solutions):
    table = {}
    for mark,tables,rows in labels():
        assert COMMON <= rows and len(rows) == 120
        assert set(map(int,tables.split(' or '))) == solutions[rows]
        code = read(FIVE_ROWS,rows)
        assert code not in table
        table[code] = (mark,tables,rows)
    assert len(table) == 22 and {v[2] for v in table.values()} == set(solutions)
    assert all(x.translate(SHIFT) == y for x,y in zip(FIVE_ROWS,FIVE_ROWS[1:]+FIVE_ROWS[:1]))
    for code,(mark,tables,rows) in table.items():
        shifted = frozenset(x.translate(SHIFT) for x in rows)
        assert table[code[-1]+code[:-1]][1:] == (tables,shifted)
    for key,mark,tables in [('00000','None','3 or 5'),('11111','Bell 1','7'),
                            ('12222','Bell 5','7'),('11212','16 25 34','27 or 30'),
                            ('10222','16 25 34','31'),('00222','16 25 34','32')]:
        assert table[key][:2] == (mark,tables)
    binary = [k for k in table if '0' not in k]
    assert len(binary) == 11 and all(s.count('1') % 2 for s in binary)
    for pos in range(5):
        assert len({s[:pos]+s[pos+1:] for s in binary}) == 11
    # To distinguish tables 31 and 32 for each pairing, a question must
    # have b paired with e in it. Each question can do this for just one.
    needed = []
    for p in FIVE:
        a,b = choose(p,'22012'),choose(p,'22002')
        need = {x for x in QUESTIONS if digit(x,a) != digit(x,b)}
        assert need == {x for x in QUESTIONS if position(x,p) == 3}
        assert len(need) == 12 and len(set(FIVE_ROWS) & need) == 1
        needed.append(need)
    assert set.union(*needed) == set(QUESTIONS) and sum(map(len,needed)) == 60
    # Choose the last of four questions after hearing the first three.
    # The original eleven give only two answers per question, so any
    # decision tree of depth three has at most eight leaves for them.
    readings = set()
    for k in table:
        prefix = k[:2]+k[3]
        i = 4 if prefix in ('022','221') else 2
        readings.add(prefix+k[i])
    assert len(readings) == 22
    assert all(digit(x,table[k][2]) != '0' for x in QUESTIONS for k in binary)
    return table


def render_html(table, template, target):
    rows = [TURNS[x] for x in FIVE_ROWS]
    lists = [dict(code=k, mark=m, tables=t, starts=sorted(s,key=lambda x:x[3:]))
             for k,(m,t,s) in sorted(table.items())]
    html = template.read_text(encoding='utf-8')
    for token,values in [('@@ROWS@@',rows),('@@LISTS@@',lists)]:
        assert html.count(token) == 1
        html = html.replace(token,json.dumps(values, separators=(',',':')))
    target.write_bytes(html.encode('utf-8'))


def short_key(table):
    # With two specified bells, each ordered pair of their positions
    # occurs twice in the list of sixty reference rows.
    view = {}
    for x in QUESTIONS:
        view.setdefault((x.index('1'),x.index('2')),[]).append(x)
    assert len(view) == 30 and all(len(v) == 2 for v in view.values())
    keep = [s for m,t,s in table.values()
            if all(digit(x,s) == digit(y,s) for x,y in view.values())]
    assert len(keep) == 6
    assert {read(TWO_BELLS,s) for s in keep} == {'000','111','222','211','201','200'}
    assert all(len({read(q,s) for s in keep}) < 6 for q in combinations(QUESTIONS,2))
    for mark,tables,rows in table.values():
        if rows in keep:
            assert mark in ('None','Bell 1','Bell 2','12 35 46')
            print('Three readings',read(TWO_BELLS,rows),mark,'table',tables)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--digits')
    group.add_argument('--starts',nargs=5)
    group.add_argument('--html',nargs=2,type=Path,metavar=('TEMPLATE','OUTPUT'),
                       help='build a self-contained copy of the lookup page')
    if not __debug__:
        p.error('Use Python with assertions enabled')
    a = p.parse_args()
    _, solutions = examples()
    table = chart(solutions)
    short_key(table)
    if a.html:
        render_html(table,*a.html)
        return
    if a.starts:
        code = ''
        for x,y in zip(FIVE_ROWS,a.starts):
            if y == '?':
                code += '?'
            elif y in TURNS[x]:
                code += str(TURNS[x].index(y))
            else:
                p.error('Expected one of '+' '.join(TURNS[x]))
    else:
        code = a.digits if a.digits is not None else '?????'
    if len(code) != 5 or set(code)-set('012?'):
        p.error('Enter five characters from 012?')
    hits = [k for k in sorted(table) if all(u == '?' or u == v for u,v in zip(code,k))]
    print(len(hits),'of the 22 lists agree')
    for k in hits:
        m,t,_ = table[k]
        print(k,m,'table',t)


if __name__ == '__main__':
    main()
