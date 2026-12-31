"""Check every step of Wren's hand proof for three marked bells."""
from combined_marks import NEXT, BACK, GROUP, BITS, SIX, rows
from itertools import combinations


def main():
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    selected = rows(BITS[0] ^ BITS[1] ^ BITS[2])
    inside = set(selected)
    missing = {x for x in NEXT if x[5] == '7' and x not in inside}
    outside = set(missing)
    source = {(t, k): x for x, both in NEXT.items() for k, t in enumerate(both)}
    assert len(source) == 5040

    def put(x):
        assert x not in outside and x in NEXT
        inside.add(x)
        outside.update(t for t in BACK[x[3:]] if t != x)
        assert not inside & outside

    def chain(s):
        x, *tail = s.split()
        assert x in outside
        for y in tail:
            assert source[y, 1] == x and source[y, 0] in missing
            assert y not in inside
            outside.add(y)
            x = y

    def must(x):
        assert all(y in outside for y in BACK[x[3:]] if y != x)
        put(x)

    for x, p in (('5346271', '4523167'), ('4156273', '5421367'),
                 ('2516473', '1245367'), ('2316574', '1253467')):
        assert x in selected and NEXT[x][0] == p and NEXT[x][1] in missing
        put(p)
    chain('5243167 4512367 1435267 3124567')
    chain('4251367 5432167 3514267')
    chain('2415367 1234567')
    must('2314567')
    assert NEXT['2314567'] == ('1253746', '1253467')
    assert NEXT['2316574'][0] == '1253467' and NEXT['2316574'][1] in missing
    put('1253746')
    assert source['2314567', 0] == '3426175' in missing and source['2314567', 1] == '3425167'
    put('3425167')
    chain('2345167 4213567 1452367')
    assert set(NEXT['1354267']) == {'5123467', '5123746'} <= outside
    outside.add('1354267')
    must('5134267')
    assert source['5134267', 1] == '1452367' in outside
    assert source['5134267', 0] == '1456372' in missing
    print('The six 5134267 has neither predecessor. All steps checked.')

    triples = {''.join(sorted('123'.translate(t))) for t, p in GROUP}
    others = {''.join(x for x in SIX if x not in s) for s in triples}
    assert len(triples) == len(others) == 10 and not triples & others
    assert triples | others == {''.join(x) for x in combinations(SIX, 3)}
    print('The 10 relabelled triples and their 10 complements account for all 20.')


if __name__ == '__main__':
    main()
