"""Rearrange the printed 391 into the printed 394. Standard library only.

Run in the directory with the two 5,039s and 5002-match-393.txt.
Compare calling positions, full sets of rows, and individual changes directly.
"""
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
PN={'1':'1325476','3':'2135476','P':'2143657','B':'2143576'}


def ring(r,pn):
    out=[r]
    for c in pn:
        r=''.join(r[int(i)-1] for i in PN[c])
        out.append(r)
    return out


def read(b):
    lines=(HERE / 'callings' / f'open-5039-{b}.txt').read_text().splitlines()[5:]
    word=''.join(''.join(line.split()[-7:-1]) for line in lines)
    assert len(word)==840 and word[-1]=='-' and word.count('B')==b
    return word[:-1]


def moves(seq):
    return set(zip(seq,seq[1:]))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    a,b=read(391),read(394)
    x,y,z,t=a[:24],a[25:31],a[32:786],a[787:]
    assert list(map(len,[x,y,z,t]))==[24,6,754,52]
    assert a==x+'P'+y+'P'+z+'P'+t
    assert b==y+'B'+x+'B'+t+'B'+z
    p=ring('5126374','31313'+'31313'.join(a)+'31313')
    q=ring('6314527','31313'+'31313'.join(b)+'31313')
    assert len(p)==len(q)==len(set(p))==len(set(q))==5040
    assert len(set(p[5::6]))==840 and set(p[5::6])==set(q[5::6])
    assert q==p[150:192]+p[:150]+p[4722:]+p[192:4722]
    assert len(moves(p)&moves(q))==5036
    print('Same four strips of 150, 42, 4530 and 318 rows. Common changes 5036.')
    for u,r in [('391',p),('394',q)]:
        print(u,*(f'{r[6*j-1]} at {j}' for j in ([25,32,787,840] if u=='391' else [7,32,85,840])))
    data=(HERE / 'callings' / '5002-match-393.txt').read_text().splitlines()[10:]
    w=''.join(s.split()[2] for s in data)
    assert len(w)==834 and w.count('B')==393
    r=ring('3645271','31313'.join(w)+'313')
    assert len(r)==5003 and len(set(r))==5002 and r[0]==r[-1]
    assert q[:2856]==r[1027:3883]
    for word,rows,c,d in [(a,p,821,4989),(b,q,824,4992)]:
        match=set(zip(r[0:-1:6],w))&set(zip(rows[5::6],word))
        assert (len(match),len(moves(r)&moves(rows)))==(c,d)
        print(word.count('B'),'bobs,',c,'common calling positions,',d,'common changes with the 393.')


if __name__=='__main__':
    main()
