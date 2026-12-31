"""Read each prospective 30 both forwards and backwards. Standard library only."""
from collections import Counter, defaultdict
from itertools import product

from two_thirties import (EVEN, FIVE, FIX, PRINTED, NEXT, REF, VAR, act, changes,
                           companions, rules, selections, turn)

A, B = PRINTED
C = A+B
V = tuple(REF[companions(x)[0][3:]] for x in C)
OPTIONS = tuple((x,turn(x),turn(turn(x))) for x in V)
ENTRIES = dict(changes())
PRED = [{v[i]:k for k,v in ENTRIES.items()} for i in range(3)]


def out(x):
    # Plain target suffix, and equivalently bob target suffix.
    return NEXT[x][0][3:]


def into(y):
    # Plain predecessor suffix, and equivalently bob predecessor suffix.
    return PRED[0][y][3:]


def check_geometry():
    assert all(len(row)==len(EVEN) for row in PRED)
    assert len(set(C))==len(set(V))==10
    assert set(C)=={x for x in FIX if x.endswith('75')}
    assert set(V)=={x for x in VAR if x.endswith('75')}
    for x in EVEN:
        a,b,c,d,e,f,g = x
        assert out(x)==b+g+d+f and NEXT[x][1][3:]==b+d+f+g
        assert into(x)==f+c+g+e and PRED[1][x][3:]==e+c+f+g
        assert (x[5],ENTRIES[x][2][5])==(f,g) and f!=g
    # The 60 even symmetries carry this pair of circuits to all endings.
    keep = [h for h in EVEN if h[-1]=='7' and {act(x,h) for x in FIX}==FIX]
    assert len(keep)==60 and {act('5',h) for h in keep}==set('123456')
    for h in keep:
        assert {act(x,h) for x in VAR}==VAR
        assert all(act(turn(x),h)==turn(act(x,h)) for x in VAR)
        assert all(ENTRIES[act(x,h)]==tuple(act(y,h) for y in ENTRIES[x]) for x in C)
    # A box records which variable rows compete with a common row for a
    # plain leaving it, or with its bob destination for a plain into it.
    start, end = defaultdict(set), defaultdict(set)
    for k,choices in enumerate(OPTIONS):
        for state,x in enumerate(choices):
            start[out(x)].add((k,state))
            end[into(x)].add((k,state))
    assert len({out(x) for x in C})==len({into(x) for x in C})==10
    for j,x in enumerate(C):
        t,i = divmod(j,5)
        y = NEXT[x][1]
        assert y==C[5*t+(i+1)%5]
        assert start.pop(out(x))=={(j,2),(5*(1-t)+4-i,0)}
        assert end.pop(into(y))=={(5*t+(i-2)%5,1),(5*(1-t)+(2-i)%5,0)}
    assert all(len(group)==1 for group in [*start.values(),*end.values()])
    print('Common circuits', *C)
    print('Variable reference rows', *V)


def boxes(s):
    a,b = s[:5],s[5:]
    return [((u[i]==2)+(v[4-i]==0), (u[i-2]==1)+(v[(2-i)%5]==0))
            for u,v in [(a,b),(b,a)] for i in range(5)]


def statistics(z):
    # Erase duplicate marks in each box. Then erase the least costly
    # step of each ring, to leave it a way out.
    extra = sum((a==2)+(b==2) for a,b in z)
    used = [(a>0)+(b>0) for a,b in z]
    cost = extra+min(used[:5])+min(used[5:])
    forced = sum(v>0 for v in used)
    return extra,cost,forced


def direct_check():
    """Test the actual joins independently of the recipes for ticking boxes.

    Give each bob from a row ending in 75 one bit. The possible sources
    and targets are both indexed by that bit. At a shared plain suffix,
    at most one row can use its plain and at most one can use its bob.
    """
    names = [x for x in EVEN if x.endswith('75')]
    tag = {x:1<<i for i,x in enumerate(names)}
    previous = {y:tag[PRED[1][y]] for y in names}
    common = sum(tag[x] for x in C)
    leave,enter = Counter(),Counter()
    circuits = set()
    for x in names:
        leave[out(x)] += tag[x]
        enter[into(x)] += previous[x]
        ring,y = 0,x
        for _ in range(5):
            ring |= tag[y]
            y = NEXT[y][1]
        assert y==x and ring.bit_count()==5
        circuits.add(ring)
    assert len(circuits)==12

    def direct(s):
        rows = C+tuple(v[n] for v,n in zip(OPTIONS,s,strict=True))
        a = sum(tag[x] for x in rows)
        b = sum(previous[x] for x in rows)
        rings = [r for r in circuits if r&a==r]
        left = [k&a for k in leave.values() if (k&a).bit_count()>1]
        right = [k&b for k in enter.values() if (k&b).bit_count()>1]

        def test(last,first):
            available = (a & ~last) & (b & ~first)
            forced = 0
            for groups,missing in ((left,last),(right,first)):
                for q in groups:
                    live = q & ~missing
                    n = live.bit_count()
                    if n<2:
                        continue
                    bob = live & available
                    if n>2 or not bob:
                        return None                   # clashing plains
                    assert bob.bit_count()==1
                    forced |= bob
            if any(r&forced==r for r in rings):
                return -1                            # a separate 30
            return (common & forced).bit_count()

        n = test(0,0)
        if n is not None and n>=0:
            return True,True,True,n
        for x in rows:
            for count in (test(tag[x],0),test(0,previous[x])):
                if count is not None and count>=0:
                    assert count>=5
                    return n is not None,False,True,-1
        return n is not None,False,False,-1
    return direct


def enumerate_lists():
    possible, good, one_gap, counts = (Counter() for _ in range(4))
    direct = direct_check()
    for s in product(range(3),repeat=10):
        z = boxes(s)
        extra,cost,forced = statistics(z)
        assert sum(a+b for a,b in z)==10+s.count(0)
        assert direct(s)==(extra==0,cost==0,cost<=1,forced if not cost else -1)
        zeros = s.count(0)
        if not extra:
            possible[zeros]+=1
        if cost==0:
            good[zeros]+=1
            counts[forced]+=1
            assert min(s.count(1),s.count(2))>=2 and 6<=forced<=8
        if cost<=1:
            one_gap[zeros]+=1
            assert min(s.count(1),s.count(2))>=1 and forced>=6
        if not zeros:
            # Without zero turns a bob is avoidable exactly at a
            # change from 2 to 1 on reading alternate positions.
            assert (cost==0)==(len(set(s[:5]))==len(set(s[5:]))==2)
    assert sum(possible.values())==4610
    assert good=={0:900,1:320,2:405,3:80,4:20}
    assert one_gap=={0:1020,1:3200,2:2415,3:1180,4:360,5:120,6:10}
    assert counts=={6:120,7:640,8:965}
    for t,d in [('No clash',possible),('No 30',good),('At most one erasure',one_gap)]:
        print(t, sum(d.values()), 'by zeros', *[d[i] for i in range(11)])
    print('Compulsory bobs without erasures', sorted(counts.items()))


def marked_pair():
    selected = selections()['pair',FIVE[0]]
    choice, = [s for name,m,s in rules() if name=='pair' and m==FIVE[0]]
    word = tuple(choice[x] for x in V)
    assert word==(1,2,2,1,1)*2
    assert boxes(word)==[(0,1),(1,1),(1,1),(0,0),(0,0)]*2
    assert {x for x in selected if x.endswith('75')}==set(C)|{
        v[r] for v,r in zip(OPTIONS,word,strict=True)}
    x,y = A[:2]
    assert {t for t in selected if into(t)==into(y)}=={y,'1234675'}
    assert [p[y] for p in PRED]==['1247356','1246375','1245367']
    assert [p['1234675'] for p in PRED]==['2417356','2416375','2415367']
    # F to the competing row is impossible. A separate pair of starts
    # forces a plain leading to a wrong turn of the source of that F.
    assert {'2516473','2415673'}<=selected
    assert NEXT['2516473']==('1245367','1245673')
    assert turn('1245673')=='2415673' and turn('1245367')=='2415367'
    assert PRED[2][A[1]]=='1245367'
    # Consequently the only possible exceptional sources are the
    # last two common rows or the F predecessor of the second.
    print('Marked pairing 15 24 36', ''.join(map(str,word)))
    print('Two possible plains at',*A[-2:],'or F at',*A[-2:],PRED[2][A[1]])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check_geometry()
    enumerate_lists()
    marked_pair()
