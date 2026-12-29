"""Ring out all twenty round blocks in mirror-blocks.md. Python 3.10+."""
from itertools import permutations

BELLS = '1234567'
G = '1325476'
SHORT = '''
1234567 1235476 1324576 1325467
1452367 1453276 1542376 1543267
1672345 1673254 1762354 1763245
'''.split()
LONG = '1245367 1354267 1432576 1523476'.split()
W = ''.join('''
BBPBBPBBPB BBBPPPBBPP PPPBBBBPPB
PBPBBPBPPB BBBPPPBBBB PPPBBBPPBB
PPPPPPBPPB BBPPPPPBBP BBPPPBBBPP
'''.split())


def step(r, place):
    v = list(r)
    for i in (*range(0,place-1,2), *range(place,7,2)):
        v[i:i+2] = reversed(v[i:i+2])
    return ''.join(v)


def reflected(r):
    return (r[0]+r[2]+r[1]+r[4]+r[3]+r[6]+r[5]).translate(str.maketrans(BELLS,G))


def blocks():
    for r in SHORT:
        yield r,'PBBBP'*2
    for r in LONG:
        yield r,W
        yield reflected(r),W[::-1]


def check():
    assert len(W)==90 and W.count('B')==45 and set(W)=={'P','B'}
    assert all(W[i:]+W[:i]!=W for i in range(1,len(W)))
    arrows,seen={},set()
    bobs=0
    for r,w in blocks():
        h=r
        bobs+=w.count('B')
        for c in w:
            a=r
            for j in (3,1,3,1,3,5 if c=='B' else 7):
                assert r not in seen
                seen.add(r)
                r=step(r,j)
            arrows[a]=r
        assert r==h
        print(h,len(w)*6,'changes',w.count('B'),'bobs')
    assert bobs==432 and len(arrows)==840
    assert seen==set(map(''.join,permutations(BELLS)))
    assert all(arrows[reflected(v)]==reflected(u) for u,v in arrows.items())
    print('Every row once in twenty round blocks, 432 bobs, reflection checked.')
    return arrows


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Use assertions')
    check()
