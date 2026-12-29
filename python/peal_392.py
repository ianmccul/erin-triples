"""Ring the open 391 and turn it into a peal with 392 bobs and two singles.

The directions used here put singles at sixes 650 and 840.
Python 3.10 or later with assertions on. No local imports or input files.
"""
import argparse
from collections import Counter
from itertools import permutations
from pathlib import Path

ROUNDS = '1234567'
OPEN = """
PPPPPBBPPP PBPPBPPPBP BPBPPBPBPB BBBPBPBPBB BBPPPBBBBP BPBPBBBBPB
PBPBPBPPBP BPBBBBPBPB PBBBBPPPBB BBPBPBPBBB BPBPBPBPBP PBPPPPPBBP
PPPBPPBPBP PPBBPPPPBP PBPPPBPBPB PPBPBPBBBB PBPBPBBBBP PPBBBBPBPB
PBBBBPBPBP BPBPPBPPPP PBBPPPPBPP BPPPBPBPBP PBPPPPBBPB PBPBBBBPBP
BPBBBBPPPB BBBPBPBPBB BBPBPBPPBP BPBPBPBBBB PBPBPBBBBP PPBBBBPBPB
PBBBBPBPBP PBPBPBPPPB PPBPPPPBBP PPPPBPPBPB PBPPPBPPBP PPPBBPPPBP
BPPBPPPPBB PPPPPBPPBP BPBPPPBPPB PPPPBBPPPB PBPPBPPPPB BPPPPPBPPB
BPBPPPPBBB BPBPPPBBPP PPBPPBPBPP BBPBPBPBBB BPBPBPBBBB PPPBBBBPBP
BPBBBBPBPB PPBPBPBPPP BPPBPPPPBB PPPBPBPPBP PPPBBPPPPP BPPBPBPBPP
PBPPBPPPPB BPPPPPBPPB PBPBPBPBBB BPBPBPBBBB PPPBBBBPBP BPBBBBPBPB
PPBPBPBPPP BPPBPPPPBB PPPBPBPPBP PPPBBPPPPP BPPBBPBPPP PBBBBPBPPP
BBPPPPBPPB PPPBPBPBPP BPBPBBBBPB PBPBBBBPPP BBBBPBPBPB BBBPBPBPBP
BPPBPPPPPB BPPPPBPPBP BPPPBBPPPP BPPBPPPBPB PBPPBPBPBB BBPBPBPBBB
BPPPBBBBPB PBPBBBBPBP BPBPBPPPPB BBBPPPBBBB PBPBPBBBBP PPBBBBPBP-
"""
NOTATION = {'P': '7', 'B': '5', 'S': '567', '-': ''}
ROOT = Path(__file__).resolve().parents[1]


def apply(row, places):
    out = list(row)
    k = 0
    while k < 7:
        if str(k+1) in places:
            k += 1
        else:
            assert k < 6 and str(k+2) not in places
            out[k], out[k+1] = out[k+1], out[k]
            k += 2
    return ''.join(out)


def ring(word):
    rows = [ROUNDS]
    assert len(word) == 840 and '-' not in word[:-1]
    for c in word:
        for p in ('3', '1', '3', '1', '3', NOTATION[c]):
            if p:
                rows.append(apply(rows[-1], p))
    assert len(rows) == (5040 if word[-1] == '-' else 5041)
    assert set(rows[:5040]) == {''.join(p) for p in permutations(ROUNDS)}
    assert rows[-1] == ('2143765' if word[-1] == '-' else ROUNDS)
    return rows


def calling():
    old = ''.join(OPEN.split())
    assert Counter(old) == {'B':391, 'P':448, '-':1}
    a = ring(old)
    assert old[24] == old[674] == 'P'
    assert a[149:151] == ['1234657', '2143567']
    assert a[4049:4051] == ['1234765', '2143675']
    # Break at the two plains, join outside pieces by a bob and
    # read the middle piece backwards between the two singles.
    x, y, z = old[:24], old[25:674], old[675:-1]
    forward = x + 'B' + z + 'S' + y[::-1] + 'S'
    new = y + 'S' + z[::-1] + 'B' + x[::-1] + 'S'
    assert new == forward[:-1][::-1] + 'S'
    assert Counter(new) == {'B':392, 'P':446, 'S':2}
    b = ring(forward)
    assert b == a[:150] + a[4050:] + a[150:4050][::-1] + [ROUNDS]
    c = ring(new)
    assert c[3899:3901] == ['2143765', '1234765']
    assert c[5039:] == ['2143567', ROUNDS]
    assert c[2520] == '6134527'
    # The printed direction starts just after the first omitted plain.
    tr = str.maketrans(a[150], ROUNDS)
    expected = a[150:4050] + a[4050:][::-1] + a[:150][::-1] + [a[150]]
    assert c == [r.translate(tr) for r in expected]
    return (old, a), (new, c)


def display(word, rows):
    closed = word[-1] != '-'
    label = ('5040 Erin Triples with 392 bobs and two singles' if closed else
             '5039 Erin Triples with 391 bobs, companion to the 392')
    out = [label, '', 'Start from rounds at the beginning of a six.',
           'P = 3.1.3.1.3.7    B = 3.1.3.1.3.5    ' +
           ('S = 3.1.3.1.3.567' if closed else '- = 3.1.3.1.3 only'), '',
           'Sixes      Calls in groups of ten                                               End row']
    for i in range(0, 840, 60):
        letter = ' '.join(word[j:j+10] for j in range(i, i+60, 10))
        last = rows[min(len(rows)-1, 6*(i+60))]
        out.append(f'{i+1:3}-{i+60:3}    {letter}    {last}')
    if closed:
        out.extend(['', 'Singles at changes 3900 and 5040',
                    '    2143765    1234765',
                    '    2143567    1234567'])
    else:
        out.extend(['', 'The plains after sixes 25 and 675 are the two cuts.',
                    'For the 392 ring 26-674, S, 839 down to 676, B, 24 down to 1, S.'])
    return '\n'.join(out) + '\n'


def pieces(text):
    """Read the 15 lines of letters from the handout or the plain text."""
    from re import fullmatch
    parts = {}
    for line in text.splitlines():
        s = ''.join(line.split())
        if not s or not fullmatch(r'[XYZ]?[PB]*',s):
            continue
        if s[0] in 'XYZ':
            key = s[0]
            assert key not in parts
            parts[key] = ''
            s = s[1:]
        if parts:
            parts[key] += s
    x,y,z = (parts[c] for c in 'XYZ')
    assert (len(x),len(y),len(z)) == (24,649,164)
    old,new = calling()
    assert old[0] == x+'P'+y+'P'+z+'-'
    assert new[0] == y+'S'+z[::-1]+'B'+x[::-1]+'S'
    print('All three pieces and both assemblies checked.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='write both callings')
    parser.add_argument('--rows', type=Path, help='TSV for both, including rounds')
    parser.add_argument('--pieces', type=Path, help='also check X, Y and Z from a PDF or text file')
    a = parser.parse_args()
    if a.pieces:
        if a.pieces.suffix.lower() == '.pdf':
            import subprocess
            text = subprocess.check_output(['pdftotext','-layout',a.pieces,'-'],text=True)
        else:
            text = a.pieces.read_text()
        pieces(text)
    old, new = calling()
    for dest, (word, rows) in zip(('open-5039-for-392.txt', '5040-392-two-singles.txt'),
                                  (old, new), strict=True):
        page = display(word, rows)
        if a.write:
            (ROOT / 'callings' / dest).write_text(page)
        elif (ROOT / 'callings' / dest).exists():
            assert (ROOT / 'callings' / dest).read_text() == page
        print(len(rows)-1, 'changes,', len(set(rows)), 'different rows,',
              word.count('B'), 'bobs,', word.count('S'), 'singles, finish', rows[-1])
    if a.rows:
        with a.rows.open('w') as f:
            print('After change', 'Open 391', 'Round 392', sep='\t', file=f)
            for j, (x, y) in enumerate(zip(old[1]+[''], new[1], strict=True)):
                print(j, x, y, sep='\t', file=f)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main()
