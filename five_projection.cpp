// C5 fixes bells 1 and 2. Project to all front triples containing 1.
// One of the two choices of fixed bell must pass this test.
// Input from paired_actions.py --one-bell, class 82.
#define ERIN_TRIPLE
#include "paired_actions.cpp"

namespace {
vector<int> stable, arcs;
Mask visible;
Word units=0, witnesses=0;
void prepare_gate() {
    assert(label==82 && dim==47 && screens[0].batch_size==(Word(1)<<17));
    visible=screens[0].visible;
    assert(visible==((Mask(1)<<30)-1));
    Mask both=0;
    // The two orbits of front triples containing both fixed bells.
    for (int c:{0,1,2,3,4,5,10,15,20,25}) both|=Mask(1)<<c;
    int n0=0,n1=0;
    for (int i=0;i<int(edges.size());++i) {
        const EdgeOrbit& e=edges[i];
        if (e.sites & both) {
            assert(!(e.sites & ~both));
            if (e.sites & 1) {assert(e.sites==31);++n0;}
            else {assert(e.sites==(both^31));++n1;}
        }
        if (e.sites & visible) continue;
        // An exceptional singleton matters only if both ends are
        // visible. Visibility is invariant under the five-cycle.
        int inside=0;
        for (Site s:e.edges) {
            int c=s.cube,d=links[c][s.pos/3].cube;
            inside+=int((visible>>c)&(visible>>d)&1);
        }
        assert(!inside || inside==int(e.edges.size()));
        if (inside) arcs.push_back(i);
    }
    assert(n0==72 && n1==72 && arcs.size()==144);
    for (int i=0;i<int(images.size());++i) {
        bool ok=true;
        for (int j=0;j<17;++j) if (images[i].change[j]>>17) ok=false;
        if (ok) stable.push_back(i);
    }
    assert(stable.size()==4 && stable.front()==0);
}

// Either drop a cube containing both fixed bells, or keep the entire
// section and allow one specified forbidden singleton. A proof obtained
// on a smaller set of cubes also applies to the entire section if it
// avoids the exceptional pair. Timeouts always pass.
bool screen(const Field& v) {
    Trace base{};
    for (int c=0;c<30;++c) {
        active[c]=&table[v[c]];
        base.domains[c]=active[c]->all;
    }
    vector<int> remain;
    for (int c:{0,5}) {
        omit={c,-1,-1};
        Trace t=base;
        t.domains[c]=0;
        Mask used=visible^(Mask(1)<<c);
        stop=proof_nodes+limit_per_test;
        fill_n(used_edge,cubes,0);
        Mask proof=fail(t,Queue{used},used);
        if (!proof) return true;
        assert(!(proof & ~used));
        if (c==0) {
            for (int i:arcs) if (!edges[i].disjoint(proof)) remain.push_back(i);
        } else {
            erase_if(remain,[&](int i){return edges[i].disjoint(proof);});
        }
    }
    for (int i:remain) {
        omit=edges[i].edges.front();
        stop=proof_nodes+limit_per_test;
        Trace t=base;
        if (!fail(t,Queue{visible},visible)) return true;
    }
    return false;
}

void test_range(Word a,Word b) {
    auto start=chrono::steady_clock::now();
    assert(a<b && b<=Word(1)<<30);
    for (Word i=a;i<b;++i) {
        Word x=(i^(i>>1))<<17;
        Word orbit[4];
        int n=0;
        for (int s:stable) {
            Word y=(to_original(images[s].change,x)>>17)<<17;
            if (y<x) {n=0;break;}
            if (find(orbit,orbit+n,y)==orbit+n) orbit[n++]=y;
        }
        if (!n) continue;
        assert(4%n==0);
        ++reps;units+=n;
        if (screen(value(raw,x))) {
            cout<<"ok "<<(x>>17)<<'\n';
            ++witnesses;
        }
    }
    cout<<"done "<<a<<" "<<b<<" "<<reps<<" "<<units<<" "<<witnesses<<" "
        <<proof_nodes<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
}

int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc==4);
    read_input();
    prepare_gate();
    limit_per_test=stoull(argv[3]);
    test_range(stoull(argv[1]),stoull(argv[2]));
}
