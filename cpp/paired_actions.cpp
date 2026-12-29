// Share a necessary test across placements of the six omissions.
// Build with assertions, e.g. g++ -std=c++20 -O3 -march=native.
#define ERIN_UNION
#define ERIN_PAIRED
#include "near_actions.cpp"
#include <bitset>

namespace {
// Every domain reduction has a proof involving only particular cubes.
// Dropping any two other cubes preserves that reduction. Branching is
// handled by taking the union of the proofs for the two alternatives.
struct Site {
    int missing, cube, pos;
};
Word used_edge[cubes];
int partner[cubes][72];
Site omit;
struct Trace {
    State domains;
    int logs = 0;
};
struct Event {
    Mask cut;
    int source, bit, target;
};
// On one branch, each reduction removes at least one of at most
// 69 colourings at its target.
Event events[70*70];
void erase(Trace& t, int to, Mask cut, int from=-1, int code=0) {
    assert(t.logs < 70*70);
    events[t.logs++] = {cut,from,code,to};
    t.domains[to] &= ~cut;
}
Mask explain(const Trace& t, int empty) {
    Mask wanted[cubes]{};
    Mask proof=Mask(1)<<empty;
    wanted[empty]=active[empty]->all;
    for (int j=t.logs; j--; ) {
        const auto& e=events[j];
        if (!(e.cut & wanted[e.target])) continue;
        wanted[e.target]&=~e.cut;
        if (e.source<0) continue;  // a branch hypothesis
        int c=e.source;
        proof |= Mask(1)<<c;
        const auto& u=*active[c];
        int k=e.bit;
        const auto& slot=u.slot[k<48 ? k%24 : (k-48)/3];
        // Identify which source choices must have been ruled out to
        // send this exclusion. For a singleton the other positions
        // are the alternatives, and triples already send every bit.
        if (k>=48) {
            int a=partner[c][k-48];
            used_edge[a/36] |= Word(1)<<(a%36);
        }
        Mask bad=k<24 ? slot.small : k<48 ? u.all&~slot.small :
                     slot.small&~slot.singleton[(k-48)%3];
        wanted[c] |= bad;
    }
    for (Mask m:wanted) assert(!m);
    return proof;
}
struct EdgeOrbit {
    vector<Site> edges;
    Mask sites=0;
    bool disjoint(Mask proof) const {
        if (!(sites & ~proof)) return false;
        for (Site s : edges) {
            if (proof>>s.missing&1) continue;
            if (!(used_edge[s.cube]>>s.pos&1)) return true;
        }
        return false;
    }
};
struct Image {
    vector<Word> change;
    vector<int> pairs;
    Word now = 0;
};
struct Work {
    int job;
    vector<Field> columns;
    Word passed = 0;
};
vector<Work> jobs;
vector<Image> images;
vector<EdgeOrbit> edges;
vector<Field> raw;
int label, dim;
Word proof_nodes, attempts, immediate, reps, actual, remaining, limit_per_test=32;
int policy = 0;
Word stop;
Mask neighbor[cubes][slots];

void set_links();
void read_section();
void read_input() {
    geometry();
    int w, s, n;
    cin >> label >> dim >> w >> s >> n;
    assert(cin && 0<dim && dim<50 && 0<w && 0<s && 0<n && n<=1024);
    raw.resize(dim+1);
    for (auto& a : raw) a=get_field();
    for (int j=0;j<n;++j) {
        int k,z;cin>>k>>z;
        assert(k==j && z>0);
        EdgeOrbit orbit;
        while (z--) {
            int x,c,j;cin>>x>>c>>j;
            assert(0<=x && x<cubes && 0<=c && c<cubes && 0<=j && j<36);
            orbit.edges.push_back({x,c,j});
            orbit.sites|=Mask(1)<<x;
        }
        edges.push_back(orbit);
    }
    images.resize(s);
    for (auto& elem : images) {
        elem.change.resize(dim);
        for (Word& a : elem.change) {
            cin>>a;assert(0<a && a<(Word(1)<<dim));
        }
        elem.pairs.resize(w);
        for (int& i : elem.pairs) {
            cin>>i;assert(0<=i && i<n);
        }
    }
    for (int i=0;i<dim;++i) assert(images[0].change[i]==(Word(1)<<i));
    jobs.resize(w);
    for (auto& a : jobs) {
        cin>>a.job;
        a.columns.resize(dim+1);
        for (Field& f : a.columns) f=get_field();
    }
    cin >> ws;
    if (!cin.eof()) read_section();
    assert(cin.eof());
    set_links();
}
void set_links() {
    for (int c=0;c<cubes;++c) for (int i=0;i<slots;++i) {
        const auto& e=links[c][i];
        neighbor[c][i] = Mask(1)<<e.cube;
        for (int j=0;j<3;++j) {
            int pos=3*i+j;
            partner[c][pos]=i<12 ? 36*c+pos : 36*e.cube+3*e.slot+e.forbidden[j];
            assert(links[e.cube][e.slot].forbidden[e.forbidden[j]]==j);
        }
    }
}

// A nonempty mask proves impossibility on those cubes alone.
// A timeout or success gives an empty mask, so neither prunes.
Mask fail(Trace& t, Queue q, Mask used) {
    if (++proof_nodes > stop) return 0;
    State& d=t.domains;
    while (q.waiting) {
        int c=q.pop();
        Mask common=exclusions(*active[c],d[c]);
        Mask fresh=common & ~d.sent[c];
        d.sent[c]=common;
        for (;fresh;fresh&=fresh-1) {
            int k=first(fresh);
            int i=k<48 ? k%24 : (k-48)/3;
            if (!(used & neighbor[c][i])) continue;
            if (k>=48 && partner[c][k-48]==36*omit.cube+omit.pos) continue;
            const auto& e=links[c][i];
            const auto& b=active[e.cube]->slot[e.slot];
            Mask cut=k<24 ? b.small : k<48 ? ~b.small :
                     b.singleton[e.forbidden[(k-48)%3]];
            Mask& y=d[e.cube];
            if (y&cut) {
                erase(t,e.cube,cut,c,k);
                if (!y) return explain(t,e.cube);
                q.add(e.cube);
            }
        }
    }

    int pick=-1,best=130;
    Mask split=0;
    for (int c=0;c<cubes;++c) {
        int n=size(d[c]);
        if (n<2 || n>=best) continue;
        unsigned pending=unsigned(~(d.sent[c]|(d.sent[c]>>slots)))&4095u;
        while (pending) {
            int i=countr_zero(pending);
            if (neighbor[c][i]&used) {
                pick=c;best=n;split=d[c]&active[c]->slot[i].small;
                break;
            }
            pending &= pending-1;
        }
    }
    if (pick<0) return 0; // A relaxation is sufficient here.
    assert(split && split!=d[pick]);
    Queue next{Mask(1)<<pick};
    Trace child=t;
    erase(child,pick,~split);
    Mask a=fail(child,next,used);
    if (!a) return 0;
    erase(t,pick,split);
    Mask b=fail(t,next,used);
    return b ? a|b : 0;
}

using Flags=bitset<1024>;
Flags filter(const Field& v, Mask visible, const Flags& allowed) {
    Trace base;
    for (int c=0;c<cubes;++c) {
        active[c]=&table[v[c]];
        base.domains[c]=(visible>>c&1) ? active[c]->all : 0;
    }
    Flags passed;
    vector<int> todo;
    for (int i=int(edges.size())-1;i>=0;--i) if (allowed.test(i)) todo.push_back(i);
    auto attempt=[&](Site site) {
        omit=site;
        ++attempts;
        Trace local=base;
        Mask kept=visible;
        if (site.missing>=0) {
            kept&=~(Mask(1)<<site.missing);
            local.domains[site.missing]=0;
        }
        stop=proof_nodes+limit_per_test;
        fill_n(used_edge,cubes,0);
        Mask proof=fail(local,Queue{kept},kept);
        if (!proof) return false;
        assert(!(proof&~kept));
        int n=0;
        for (int i:todo) if (!edges[i].disjoint(proof)) todo[n++]=i;
        todo.resize(n);
        return true;
    };
    if (!policy && !attempt({-1,-1,-1}) && visible!=all_cubes)
        return allowed; // no proof even without the exceptional sites
    if (todo.empty()) ++immediate;
    Mask unknown=all_cubes^visible;
    while (!todo.empty()) {
        int i=todo.back();
        // First try dropping just the cube. A proof might be useful
        // on many placements of the exceptional singleton.
        bool no_proof=false;
        Mask holes=edges[i].sites;
        if (!(unknown&holes)) {
            int x=first(holes);
            if (!attempt({x,-1,-1})) {
                unknown|=holes;
                no_proof=true;
            }
            if (todo.empty() || todo.back()!=i) continue;
        } else no_proof=true;
        if (no_proof || !attempt(edges[i].edges.front())) {
            passed.set(i);
            todo.pop_back();
        }
        assert(todo.empty() || todo.back()!=i);
    }
    return passed;
}

Field value(const vector<Field>& cols,Word n) {
    Field v=cols[0];
    for (;n;n&=n-1) {
        const Field& a=cols[1+countr_zero(n)];
        for (int c=0;c<cubes;++c) v[c]^=a[c];
    }
    return v;
}

// Optional basis supplied by paired_actions.py --one-bell. The new
// coordinates are used only for grouping and for choosing an orbit
// representative. The exact search still sees the original coordinates.
struct Screen {
    Word batch_size;
    Mask visible;
    Word last=~Word(0);
    Flags bulk{};
};
vector<Screen> screens;
vector<Word> original;
Word to_original(const vector<Word>& cols, Word x) {
    if (cols.empty()) return x;
    Word y=0;
    for (;x;x&=x-1) y^=cols[countr_zero(x)];
    return y;
}

void read_section() {
    int n;
    cin>>n;
    assert(cin && label>=66 && label<=82 && n>0 && n<dim);
    Mask section=0;
    for (int i=0;i<30;++i) {
        int c;cin>>c;
        assert(cin && 0<=c && c<cubes);
        section|=Mask(1)<<c;
    }
    assert(size(section)==30);
    original.resize(dim);
    vector<Word> inverse(dim);
    for (Word& x:original) cin>>x;
    for (Word& x:inverse) cin>>x;
    assert(cin);
    cin>>ws;
    for (Word x:original) assert(x && x<(Word(1)<<dim));
    for (Word x:inverse) assert(x && x<(Word(1)<<dim));
    vector<Field> changed=raw;
    for (int j=0;j<dim;++j) {
        assert(to_original(inverse,original[j])==(Word(1)<<j));
        assert(to_original(original,inverse[j])==(Word(1)<<j));
        changed[j+1]=value(raw,original[j]);
        for (int c=0;c<cubes;++c) {
            changed[j+1][c]^=raw[0][c];
            if (j<n && (section>>c&1)) assert(!changed[j+1][c]);
        }
    }
    raw.swap(changed);
    // The first section contains the 30 cubes above. For each smaller
    // batch add every cube unchanged by all the remaining low bits.
    for (int width=n;width>=2;--width) {
        Mask kept=all_cubes;
        for (int c=0;c<cubes;++c) {
            for (int j=1;j<=width;++j) if (raw[j][c]) {
                kept^=Mask(1)<<c;
                break;
            }
        }
        if (width==n) assert((kept&section)==section);
        if (screens.empty() || (kept!=screens.back().visible && kept!=all_cubes))
            screens.push_back({Word(1)<<width,kept});
    }
    for (auto& m:images) {
        auto old=m.change;
        for (int j=0;j<dim;++j)
            m.change[j]=to_original(inverse,to_original(old,original[j]));
    }
}

void run(Word low,Word high) {
    Flags everywhere;
    everywhere.set();
    auto start=chrono::steady_clock::now();
    const Word mask=(Word(1)<<dim)-1;
    assert(low<high && high<=mask+1);
    Word initial=low^(low>>1);
    Field base=value(raw,initial);
    for (auto& m : images) for (Word a=initial;a;a&=a-1)
        m.now^=m.change[countr_zero(a)];
    vector<Word> done;
    for (Word i=low;i<high;++i) {
        if (i!=low) {
            int j=countr_zero(i);
            for (int c=0;c<cubes;++c) base[c]^=raw[j+1][c];
            for (auto& m : images) m.now^=m.change[j];
        }
        Word x=images[0].now;
        assert(x==(i^(i>>1)));
        if (any_of(images.begin()+1,images.end(),[&](const Image& m){return m.now<x;})) continue;
        ++reps;
        // In the Gray code the high bits are constant on each batch.
        // A proof on the visible cubes applies to every extension. Each
        // smaller batch lies entirely within the preceding larger one.
        const Flags* bulk=&everywhere;
        for (auto& s:screens) {
            if ((x & -s.batch_size)!=s.last) {
                s.last=x & -s.batch_size;
                s.bulk=filter(base,s.visible,*bulk);
            }
            bulk=&s.bulk;
            if (bulk->none()) break;
        }
        Flags pass;
        if (bulk->any()) pass=filter(base,all_cubes,*bulk);
        done.clear();
        bool checked_zero=false;
        for (const auto& m : images) {
            if (find(done.begin(),done.end(),m.now)!=done.end()) continue;
            done.push_back(m.now);
            if (pass.none()) continue;
            for (int j=0;j<int(jobs.size());++j) {
                if (!pass.test(m.pairs[j])) continue;
                auto& a=jobs[j];
                if (!m.now && checked_zero) continue;
                if (!m.now) checked_zero=true;
                ++a.passed;
                Word before=hits;
                Word t=to_original(original,m.now);
                trial(a.job,t,value(a.columns,t));
                // In the zero case the field is identical in all
                // placements. Only skip the duplicates on failure.
                if (!m.now && hits!=before) checked_zero=false;
            }
        }
        actual+=done.size();
    }
    for (const auto& a:jobs) remaining+=a.passed;
    cout<<"done "<<label<<" "<<low<<" "<<high<<" "<<reps<<" "<<actual<<" "
        <<jobs.size()*actual<<" "<<remaining<<" "<<hits<<" "<<proof_nodes<<" "<<nodes<<" "<<attempts<<" "
        <<immediate<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
} // namespace

#ifndef ERIN_TRIPLE
int main(int argc,char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_input();
    if (argc>=4) limit_per_test=stoull(argv[3]);
    if (argc>=5) policy=stoi(argv[4]);
    run(argc>=2 ? stoull(argv[1]) : 0,argc>=3 ? stoull(argv[2]) : Word(1)<<dim);
}
#endif
