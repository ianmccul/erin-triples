"""Recognise Weeks's 5,002 by seven rows from each of twenty passages.

Try every possible list of six omissions and every common relabelling of
the specified rows. No restrictions on calls, order, counts or symmetry.
Python 3.10+, standard library. See shared-passages.md.
"""
from collections import Counter
from pathlib import Path

from back_calls import OTHER
from check_393 import check_exchanges, read_table, structure
from check_parts import ring
from course_prefix import BELLS, END, LISTS, PURE, ROWS, WEEKS, by_ringing
from weeks_5002 import SHORT, replay, route, weeks

T = 'PBBBBPBPBPBBBBP'
MARKS = (1, 5, 6, 8, 9, 12, 16)
HERE = Path(__file__).resolve().parents[1]
INDEX = {r:i for i,r in enumerate(ROWS)}
NEVER = 2520


def places():
    """Two starting rows and ten renamings fixing 5 and 7."""
    turn = str.maketrans(BELLS,'2641537')
    flip = str.maketrans(BELLS,'2136547')
    for head in ['1236547','1364257']:
        r = head
        for i in range(5):
            yield r
            yield r.translate(flip)
            r = r.translate(turn)
        assert r == head


def phrase(r):
    pn = '31313'+'31313'.join('7' if c=='P' else '5' for c in T)+'31313'
    return list(ring(r,pn))


def selected():
    heads = sorted(places())
    table = (HERE / 'data' / '5002-twenty.tsv').read_text().splitlines()
    assert len(table)==21 and sorted(s.split()[0] for s in table[1:])==heads
    all_choices = [phrase(r)[5::6] for r in heads]
    assert all(len(rows)==16 for rows in all_choices)
    assert len({r for rows in all_choices for r in rows})==320
    v = {rows[j-1] for rows in all_choices for j in MARKS}
    assert len(v)==140 and v <= INDEX.keys()
    return v


class Rules:
    """A start variable refers here to the row just before the calling position."""
    def __init__(self):
        self.available = []
        self.events = [[] for _ in range(2521)]
        self.tests = []
        self.slot = {}

        def add(ids, options):
            # One bit per admissible local choice. The two masks on each
            # variable retain just those choices in which it is false/true.
            k = len(self.available)
            all_bits = (1 << len(options))-1
            self.available.append(all_bits)
            tests = []
            for i, r in enumerate(ids):
                on = sum(1<<j for j,x in enumerate(options) if x>>i & 1)
                off = all_bits ^ on
                self.events[r].append((k,off,on))
                tests.append((r,on,off))
            self.tests.append(tests)

        slots, _, joints = by_ringing()
        allowed = [n for n in range(64)
                   if (n&7).bit_count()==(n>>3).bit_count()
                   and not ((n&7)==(n>>3) and (n&7).bit_count()==1)]
        assert len(allowed)==17
        # Pad the last internal 313 to 31313. A step ending at 3124567
        # returns to rounds two changes earlier. No step may end instead
        # at rounds after all five. So redirect END to rounds and disable
        # the ordinary destination at rounds.
        for joint in joints:
            dest = [NEVER if x==BELLS else INDEX[BELLS] if x==END else INDEX[x]
                    for x in joint[3:]]
            add([INDEX[r] for r in joint[:3]]+dest, allowed)
        for suffix, rows in slots.items():
            self.slot[suffix] = len(self.available)
            add([INDEX[r] for r in rows],[1,2,4])
        assert len(self.available)==1680 and INDEX[BELLS]==0

    def run(self, yes, omitted):
        active = self.available.copy()
        queue = [(NEVER,0),(0,1)]
        for s in omitted:
            k = self.slot[s]
            # Omit the whole class and force all three alternatives off.
            active[k] = 0
            queue.extend((r,0) for r,_,_ in self.tests[k])
        queue.extend((r,1) for r in yes)
        state = [-1]*2521
        for r,b in queue:
            if state[r]==1-b:
                return None
            if state[r]>=0:
                continue
            state[r]=b
            for k,off,on in self.events[r]:
                if not active[k]:
                    # The three explicit negative decisions above have
                    # replaced this class test. Its joint tests remain.
                    assert k>=840
                    continue
                left = active[k] & (on if b else off)
                if not left:
                    return None
                if left==active[k]:
                    continue
                active[k]=left
                for v,one,zero in self.tests[k]:
                    if state[v]>=0:
                        continue
                    if not (left & one):
                        queue.append((v,0))
                    elif not (left & zero):
                        queue.append((v,1))
        return state[:-1]


def verify_remaining(m, state, reference):
    """Convert both directions to the usual starts just after the call."""
    assert m in (WEEKS, OTHER)
    common, available = reference
    if m == WEEKS:
        def start(r):
            return SHORT if r==BELLS else list(ring(r,'31313'))[-1]
    else:
        # Reversing from the beginning of the short group interchanges
        # the two ends. Undo the change of names which put rounds there.
        trans = str.maketrans(BELLS, SHORT)
        def start(r):
            return r.translate(trans)
    forced = {start(r) for r,b in zip(ROWS,state) if b==1}
    possible = {start(r) for r,b in zip(ROWS,state) if b!=0}
    assert forced == common and possible == available


def check():
    w, original = weeks()
    t, printed = read_table()
    A,B = route(original),route(printed)
    ref = A.keys() & B.keys(), A.keys() | B.keys()
    assert list(map(len,ref))==[798,870]
    for c,rows in ((w,original),(t,printed)):
        rev = replay(c[::-1])
        tr = str.maketrans(BELLS,SHORT)
        assert [r.translate(tr) for r in rev[:4999:6]] == rows[4999:0:-6]
    check_exchanges(B, structure(A,B))

    rules = Rules()
    marks = selected()
    seen = Counter()
    survivors = []
    num = 0
    for perm in ROWS:
        change = str.maketrans(BELLS,perm)
        pat = tuple(sorted(INDEX[r.translate(change)] for r in marks))
        seen[pat] += 1
        if seen[pat]>1:
            continue
        labels = {ROWS[i][3:] for i in pat}
        assert len(labels)==140
        if PURE in labels:
            continue
        for m in LISTS:
            if not labels.isdisjoint(m):
                continue
            num += 1
            state = rules.run(pat,m)
            if state is None:
                continue
            assert all(state[i]==1 for i in pat)
            print('Surviving naming',perm,'omissions',*m,'decisions',Counter(state))
            verify_remaining(m,state,ref)
            survivors.append((perm,m))
    assert len(seen)==252 and set(seen.values())=={10}
    assert num==13542 and survivors==[(BELLS,WEEKS),('1273456',OTHER)]
    print(len(marks),'rows,',len(seen),'renamings,',len(LISTS),'lists,',num,'tests.')
    print('Only Weeks’s two directions. 798 forced, 870 possible, nine exchanges.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    check()
