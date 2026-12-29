"""Check public rows, with the exact title 5040 Erin Triples.

Use a directory containing q1.json, q2.json, ... from the public search
and IDrows.json for each exact match. No network access in this program.
The optional rescan prints new counts without expecting the saved snapshot.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from check_fields import canonical as pattern
from count_peals import BELLS, EVEN, canonical, end
from peal_392 import apply, calling

HERE = Path(__file__).resolve().parents[1]
PERMS = {apply(BELLS, p):letter for p,letter in
         zip(('1','3','7','5','567'),'13PBS',strict=True)}


def letter(a,b):
    return PERMS.get(''.join(str(a.index(v)+1) for v in b), '?')


def search(folder):
    results = []
    i = 1
    while True:
        page = json.loads((folder/f'q{i}.json').read_bytes())
        assert page['page'] == i
        results.extend(page['compositions'])
        if len(results) >= page['count']:
            break
        i += 1
    assert len({v['id'] for v in results}) == len(results) == page['count']
    return {v['id']:v for v in results if v['title'] == '5040 Erin Triples'}


def inspect(item, data):
    assert data['id'] == item['id']
    rows = [r[0] for r in data['rows'][1:]]
    assert len(rows) == 5041 and rows[0] == rows[-1] and len(set(rows)) == 5040
    assert all(''.join(sorted(v))==BELLS for v in rows)
    ops = ''.join(letter(a,b) for a,b in zip(rows,rows[1:]))
    if '?' in ops:
        return 'Other change'
    i = (next(j for j,c in enumerate(ops) if c in 'PBS')+1) % 6
    cyc = ops[i:]+ops[:i]
    if any(cyc[6*j:6*j+5] != '31313' for j in range(840)):
        return 'Other body'
    word = cyc[5::6]
    assert set(word) <= set('PBS')
    if word.count('S') != 2:
        return 'Other number of singles'
    before = [(j+1,rows[j][4:]) for j,c in enumerate(ops) if c == 'S']
    (a,x),(b,y) = before
    place, = (i for i,(u,v) in enumerate(zip(x,y),5) if u == v)
    rr = rows[i:-1]+rows[:i]
    active = {v if v in EVEN else end(v) for v in rr[::6]}
    assert len(active) == 840
    j = word.index('S')+1
    w = word[j:]+word[:j]
    return word.count('B'), place, a, x, b, y, active, canonical(w)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--rescan',action='store_true')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    entries = search(args.folder)
    words = {canonical(line.split('\t')[-1]):j
             for j,line in enumerate((HERE / 'data' / 'peals-392-393.tsv').read_text().splitlines()) if j}
    assert len(words) == 510
    tab = pattern(set(calling()[0][1][::6]))[0]
    totals = Counter()
    found = []
    for k,item in entries.items():
        data = json.loads((args.folder/f'{k}rows.json').read_bytes())
        result = inspect(item,data)
        if isinstance(result,str):
            totals[result] += 1
            continue
        b,place,i,x,j,y,active,key = result
        same = pattern(active)[0] == tab
        found.append((b,k,place,i,x,j,y,same,words.get(key,'')))
    print(len(entries),'exact titles',totals,'matching',len(found))
    found.sort()
    header = 'Bobs\tComplib\tSame place\tChange\tBack three\tChange\tBack three\tKind 6 counts\tNumber in minimum list'
    lines = [header]+['\t'.join(map(str,row)) for row in found]
    print('\n'.join(lines))
    if args.rescan:
        return
    assert len(entries) == 89 and totals == {'Other change':8,'Other body':1,
                                            'Other number of singles':73}
    assert [(x[0],x[1]) for x in found] == [
        (393,66636),(399,105039),(414,36500),(420,29013),(420,160783),
        (450,160855),(474,29016)]
    assert all(x[2] == 7 and x[7] for x in found)
    assert found[0][-1] == 191
    table = HERE / 'data' / 'two-singles-complib.tsv'
    text = '\n'.join(lines)+'\n'
    if args.write:
        table.write_text(text)
    if table.exists():
        assert table.read_text() == text


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    main()
