// Test the 30 cyclic front triples containing one of two fixed bells.
// Input from paired_actions.py --one-bell, class 82. The same output
// format as five_projection.cpp permits a check of the stronger screen.
#define ERIN_TRIPLE
#include "paired_actions.cpp"

namespace {
constexpr Mask visible = (Mask(1)<<30)-1;

// A possible error in the corrected table is a single missing cube
// and a single forbidden link. Given the missing cube, allow *all*
// the exceptional links that can occur with it, simultaneously.
struct Section {
    int hole;
    Mask send[30]{};
    Mask used;
    unsigned open[30]{};
    Word visits = 0, wins = 0;

    void prepare(int c0) {
        hole=c0;
        used=visible^(Mask(1)<<c0);
        int skipped=0;
        for (int c=0;c<30;++c) {
            Mask z=0;
            for (int i=0;i<24;++i) if ((neighbor[c][i]&used) && c!=hole) {
                z|=(Mask(1)<<i)|(Mask(1)<<(24+i))|(Mask(7)<<(48+3*i));
            }
            for (const auto& e:edges) for (const Site& u:e.edges) if (u.missing==c0) {
                int id=36*u.cube+u.pos;
                for (int k=0;k<72;++k) if (partner[c][k]==id) {
                    skipped+=int(z>>(48+k)&1);
                    z&=~(Mask(1)<<(48+k));
                }
            }
            send[c]=z;
            open[c]=unsigned(z)&4095;
        }
        // 24 different possibly exceptional links, in both directions.
        assert(skipped==48);
    }

    bool covers(Site s) const {
        // If the missing cube is outside the section it does no harm
        // to drop an extra cube here. The arc still has to be allowed.
        if (s.missing<30 && s.missing!=hole) return false;
        int v=s.cube,i=s.pos/3,j=s.pos%3;
        const auto& e=links[v][i];
        if (v>=30 || e.cube>=30) return true;
        return !(send[v]>>(48+s.pos)&1) &&
               !(send[e.cube]>>(48+3*e.slot+e.forbidden[j])&1);
    }

    // Only negative answers are used for pruning. This deliberately
    // omits singleton branching, and hitting the node limit passes.
    bool possible(State& state,Queue q) const {
        if (++proof_nodes>stop) return true;
        while (q.waiting) {
            int c=q.pop();
            Mask common=exclusions(*active[c],state[c]) & send[c];
            Mask fresh=common & ~state.sent[c];
            state.sent[c]=common;
            for (;fresh;fresh&=fresh-1) {
                int k=first(fresh);
                int i=k<48 ? k%24 : (k-48)/3;
                const auto& e=links[c][i];
                const auto& b=active[e.cube]->slot[e.slot];
                Mask cut=k<24 ? b.small : k<48 ? ~b.small :
                         b.singleton[e.forbidden[(k-48)%3]];
                Mask& y=state[e.cube];
                if (y&cut) {
                    y&=~cut;
                    if (!y) return false;
                    q.add(e.cube);
                }
            }
        }
        int best=129,pick=-1;
        Mask split=0;
        for (int c=0;c<30;++c) {
            if (c==hole) continue;
            int n=size(state[c]);
            if (n<=1 || n>=best) continue;
            unsigned pending=open[c]&unsigned(~(state.sent[c]|(state.sent[c]>>24)));
            if (!pending) continue;
            best=n;pick=c;
            split=state[c]&active[c]->slot[countr_zero(pending)].small;
        }
        if (pick<0) return true;
        assert(split && split!=state[pick]);
        State next=state;
        next[pick]=split;
        Queue k{Mask(1)<<pick};
        if (possible(next,k)) return true;
        state[pick]^=split;
        return possible(state,k);
    }

    bool accepts() {
        ++visits;
        State a{};
        for (int c=0;c<30;++c) a[c]=active[c]->all;
        stop=proof_nodes+limit_per_test;
        if (!possible(a,Queue{used})) return false;
        ++wins;
        return true;
    }
};

vector<Section> sections;
vector<int> stable;
Word units, witnesses;

#ifndef ERIN_OTHER_SECTIONS
void prepare() {
    assert(label==82 && dim==47 && screens[0].batch_size==(Word(1)<<17));
    assert(visible==screens[0].visible);
    Mask seen=0;
    for (const auto& e:edges) if (e.sites&visible) {
        assert(size(e.sites)==5 && !(e.sites&~visible));
        if (!(seen&e.sites)) {
            sections.emplace_back();
            sections.back().prepare(first(e.sites));
            seen|=e.sites;
        }
    }
    assert(seen==visible && sections.size()==6);
    // Every placement, including those with the hole outside these
    // 30 cubes, has an image covered by one of the six tests.
    for (const auto& e:edges) {
        bool covered=false;
        for (Site s:e.edges) for (const Section& test:sections)
            covered|=test.covers(s);
        assert(covered);
    }
    for (int i=0;i<int(images.size());++i) {
        bool ok=true;
        for (int j=0;j<17;++j) if (images[i].change[j]>>17) ok=false;
        if (ok) stable.push_back(i);
    }
    assert(stable.size()==4 && stable.front()==0);
}

#endif
bool test(Word x) {
    auto v=value(raw,x);
    for (int c=0;c<30;++c) active[c]=&table[v[c]];
    for (auto& t:sections) if (t.accepts()) return true;
    return false;
}

#ifndef ERIN_OTHER_SECTIONS
void scan(Word a,Word b) {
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
        if (test(x)) {
            cout<<"ok "<<(x>>17)<<'\n';
            ++witnesses;
        }
    }
    cout<<"done "<<a<<" "<<b<<" "<<reps<<" "<<units<<" "<<witnesses<<" "
        <<proof_nodes<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
#endif
} // namespace

#ifndef ERIN_OTHER_SECTIONS
int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc==4);
    read_input();
    prepare();
    limit_per_test=stoull(argv[3]);
    scan(stoull(argv[1]),stoull(argv[2]));
    return 0;
}
#endif
