"""Construct three open extents from the letters printed on pages 1 and 3.

Requires pdftotext from Poppler and Python 3.10+. No other search data.
"""
from collections import Counter
from itertools import permutations
from pathlib import Path
import re
import subprocess

ROUND='1234567'
ALL={''.join(p) for p in permutations(ROUND)}
HERE=Path(__file__).resolve().parents[1]
WORD='PBBBBPBPBPBBBBP'
NOTES={'3':'2135476','1':'1325476','P':'2143657','B':'2143576'}


def ring(row,pn):
    out=[row]
    for place in pn:
        row=''.join(row[int(i)-1] for i in NOTES[place])
        out.append(row)
    return out


def extract(file):
    pages=subprocess.check_output(['pdftotext','-layout',str(file),'-'],
                                  encoding='utf8').split('\f')
    def blocks(p):
        words=[]
        for line in p.splitlines():
            m=re.fullmatch(r'\s*(\d+)[–-](\d+)\s*([PB ]+)',line)
            if not m:
                continue
            i,j=int(m[1]),int(m[2])
            if i==1:
                words.append('')
            x=m[3].replace(' ','')
            assert len(words[-1])+1==i and len(x)==j-i+1
            words[-1]+=x
        return words
    x,y=blocks(pages[0])
    u,v=blocks(pages[2])
    assert tuple(map(len,[x,y,u,v]))==(474,180,270,141)
    assert [s.count('B')for s in [x,y,u,v]]==[218,89,157,77]
    w=v[:109][::-1]+v[109:][::-1]
    assert x[443]+y[0]+y[164]+u[160]+v[0]+w[0]=='BBBBBB'
    a=x[:443]+'P'+y[1:]+'P'+y[165:]+y[:164]+'P'+x[444:]
    b=u[:160]+'P'+v[1:]+v+'P'+w[1:]+w+'P'+u[161:]
    return {393:a,462:b}


def twenty():
    heads=set()
    for p in ('12634','43621'):
        for i in range(5):
            a,b,c,d,e=p[i:]+p[:i]
            heads.update([a+b+d+c+'5'+e+'7',a+d+c+e+b+'57'])
    assert len(heads)==20
    return {h:ring(h,'31313'+'31313'.join(WORD)+'31313') for h in heads}


def check_twenty(rows):
    pos={r:i for i,r in enumerate(rows)}
    for h,path in twenty().items():
        assert rows[pos[h]:pos[h]+96]==path


def check_open(w,start,bobs):
    pn='31313'+'31313'.join(w)+'31313'
    r=ring(start,pn)
    assert len(r)==5040 and set(r)==ALL
    assert len(w)==839 and w.count('B')==bobs
    change=str.maketrans(start,ROUND)
    assert [s.translate(change) for s in r]==ring(ROUND,pn)
    assert r[-1].translate(change)=='2143765'
    assert sum(w.startswith(WORD,i)for i in range(825))==20
    check_twenty(r)
    print('Open',bobs,r[0],r[-1],len(r),'distinct rows. All twenty in place.')
    return r


def check(p,bobs):
    def closed(word):
        z=ring(ROUND,'31313'.join(word)+'313')
        assert z[-1]==ROUND and len(z)==5003 and len(set(z))==5002
        return z
    assert len(p)==834 and p.count('B')==bobs and p[-1]=='P'
    z=closed(p)
    check_twenty(z[:-1])
    missing=ALL-set(z)
    rev=ALL-set(closed(p[::-1]))
    assert missing & rev=={'1325476','3124567'}
    assert {r.translate(str.maketrans(ROUND,'3215476'))for r in missing}==rev
    print('Round',bobs,len(missing),'missing, two in common with reverse.')
    w='BBPB'+p[:833]+'BP'
    r=check_open(w,'7143562',bobs+4)
    assert (r[26],r[29],r[5027])==('3215476',ROUND,'2351746')
    assert r[26:5028]==z[4999:]+z[1:4999]
    assert set(r[:26]+r[5028:])==missing
    assert len(set(zip(z,z[1:]))&set(zip(r,r[1:])))==5001
    if bobs==393:
        s=check_open(p[2:805]+p[137:173],'4261357',394)
        assert s[:4824]==z[7:4831]
        assert len(set(zip(z,z[1:]))&set(zip(s,s[1:])))==4998
    return missing


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    words=extract(HERE / 'pdf' / 'three-join.pdf')
    assert check(words[393],393)==check(words[462],462)
