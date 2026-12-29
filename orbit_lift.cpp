// Complete the two projections with three orbits of bells.
// Build with assertions enabled, see orbit-sections.md.
#define ERIN_ORBIT_LIFT
#include "orbit_sections.cpp"

namespace {
// A projection determines 26 full domains and four corners of
// another 36 cubes. Filling all of those 36 cubes leaves just two
// bits free: the last four extensions can share this second test.
Mask middle;
vector<Word> hidden_lifts, kernels;
vector<Flags> by_hole;
Word represented, evaluated, first_count, mid_count, third_count, tried_full, tried_w;
Word initial_budget, middle_budget, final_budget;

struct Second {
    Mask used, send[70]{};
    unsigned open[70]{};
    void init(int missing) {
        used = middle & ~(Mask(1) << missing);
        for (int c=0; c<70; ++c) {
            if (!(used>>c&1)) continue;
            Mask z=0;
            for (int i=0; i<24; ++i)
                if (neighbor[c][i] & used)
                    z |= (Mask(1)<<i) | (Mask(1)<<(24+i)) | (Mask(7)<<(48+3*i));
            for (const auto& g:edges)
                for (auto e:g.edges) if (e.missing==missing)
                    for (int j=0; j<72; ++j)
                        if (partner[c][j]==36*e.cube+e.pos) z&=~(Mask(1)<<(48+j));
            open[c]=unsigned(z)&4095;
            send[c]=z;
        }
    }
    bool accepts(State& s,Queue q) const {
        if (++proof_nodes>stop) return true;
        while (q.waiting) {
            int c=q.pop();
            Mask ex=exclusions(*active[c],s[c]) & send[c];
            Mask add=ex & ~s.sent[c];
            s.sent[c]=ex;
            while (add) {
                int k=first(add);
                add&=add-1;
                int i=k<48 ? k%24 : (k-48)/3;
                const auto& e=links[c][i];
                const auto& u=active[e.cube]->slot[e.slot];
                Mask cut=k<24 ? u.small : k<48 ? ~u.small : u.singleton[e.forbidden[(k-48)%3]];
                Mask& v=s[e.cube];
                if (cut&v) {
                    v&=~cut;
                    if (!v) return false;
                    q.add(e.cube);
                }
            }
        }
        int p=-1,best=129;
        Mask d=0;
        for (int c=0; c<70; ++c) {
            unsigned a=open[c]&~unsigned(s.sent[c]|(s.sent[c]>>24));
            if (!a) continue;
            int n=size(s[c]);
            if (n>=best) continue;
            p=c;
            best=n;
            d=s[c]&active[c]->slot[countr_zero(a)].small;
        }
        if (p<0) return true;
        assert(d && d!=s[p]);
        Queue k{Mask(1)<<p};
        State next=s;
        next[p]=d;
        if (accepts(next,k)) return true;
        s[p]^=d;
        return accepts(s,k);
    }
};
vector<Second> extended;
void setup() {
    start();
    assert(edges.size()==840 && jobs.size()==105 && images.size()==8);
    middle=part;
    for (int c:outer) middle|=Mask(1)<<c;
    assert(size(middle)==62);
    for (Word j=0;j<(Word(1)<<hidden);++j) {
        auto v=value(raw,j);
        bool good=true;
        for (int c=0;c<70;c++)
            if ((middle>>c&1) && raw[0][c]!=v[c]) good=false;
        if (good) kernels.push_back(j);
    }
    assert(kernels.size()==4);
    for (Word j=0;j<(Word(1)<<hidden);++j) {
        bool low=true;
        for (Word k:kernels) if ((k^j)<j) low=false;
        if (low) hidden_lifts.push_back(j);
    }
    assert(hidden_lifts.size()*4==Word(1)<<hidden);
    assert(check.size()<=32);
    Flags all;
    for (const auto& z:check) {
        int hole=z.drop;
        by_hole.emplace_back();
        extended.emplace_back();
        auto& t=extended.back();
        t.init(hole);
        for (int i=0;i<int(edges.size());++i) if (edges[i].sites>>hole&1) {
            assert(!(all.test(i)));
            all.set(i);
            by_hole.back().set(i);
            bool good=false;
            for (auto e:edges[i].edges) if (e.missing==hole) {
                auto b=links[e.cube][e.pos/3];
                int j=3*b.slot+b.forbidden[e.pos%3];
                good|=!(t.send[e.cube]>>(48+e.pos)&1) && !(t.send[b.cube]>>(48+j)&1);
            }
            assert(good);
        }
    }
    assert(all.count()==edges.size());
}

void full_trial(Word n, const Field& v) {
    ++tried_full;
    State initial;
    for (int c=0;c<cubes;++c) {
        active[c]=&table[v[c]];
        initial[c]=active[c]->all;
    }
    auto hit=initial;
    if (!search(hit,Queue{all_cubes})) return;
    cout<<"full "<<label<<" "<<to_original(original,n);
    for (int c=0;c<cubes;c++) {
        auto& a=*active[c];
        int k=first(hit[c]);
        cout<<" "<<a.encoding[k];
        for (int j=0;j<12;j++)
            reference[c][j]=int((a.parity>>j)&1) + (a.slot[j].small>>k&1 ? 0:2);
    }
    cout<<endl;
    exclude_reference=true;
    if (search(initial,Queue{all_cubes})) {
        cout<<"additional "<<to_original(original,n)<<endl;
        exit(3);
    }
    exclude_reference=false;
}

void visit(Word n, unsigned permitted) {
    Word orbit[8];
    int count=0;
    for (auto& m:images) {
        Word y=to_original(m.change,n);
        if (y<n) return;
        if (find(orbit,orbit+count,y)==orbit+count) orbit[count++]=y;
    }
    assert(count && 8%count==0);
    ++evaluated;
    Flags allow;
    while (permitted) {
        allow|=by_hole[countr_zero(permitted)];
        permitted&=permitted-1;
    }
    auto v=value(raw,n);
    limit_per_test=final_budget;
    auto pass=filter(v,all_cubes,allow);
    if (!pass.any()) return;
    ++third_count;
    // A full solution satisfies every relaxation of this field.
    if (pass.count()==edges.size()) full_trial(n,v);
    int seen=0;
    for (const auto& m:images) {
        auto u=to_original(m.change,n);
        if (find(orbit,orbit+seen,u)!=orbit+seen) continue;
        assert(u==orbit[seen++]);
        auto t=to_original(original,u);
        for (int j=0;j<int(jobs.size());++j) if (pass.test(m.pairs[j])) {
            auto& a=jobs[j];
            ++tried_w;
            trial(a.job,t,value(a.columns,t));
        }
    }
    assert(seen==count);
}

void complete(Word x) {
    Word z=x<<hidden;
    unsigned possible=0;
    vector<Word> projection;
    for (auto& m:images) {
        Word y=to_original(m.change,z)>>hidden;
        assert(y>=x);
        if (find(projection.begin(),projection.end(),y)==projection.end()) projection.push_back(y);
    }
    assert(8%projection.size()==0);
    represented+=projection.size()<<hidden;
    auto v=value(raw,z);
    Local base{};
    for (int j=0; j<M; ++j) {
        int c=src[j];
        loc[j]=j<26 ? &table[v[c]] : smaller[j]->get(v[c]);
        base[j]=loc[j]->all;
    }
    limit_per_test=initial_budget;
    fill_n(weight,M,1);
    for (int j=0;j<int(check.size());j++)
        if (check[j].accepts(base)) possible|=1u<<j;
    if (!possible) return;
    first_count+=popcount(possible);
    for (Word lo:hidden_lifts) {
        Word y=z|lo;
        auto cval=value(raw,y);
        State a{};
        for (int c=0;c<70;++c) {
            active[c]=&table[cval[c]];
            a[c]=active[c]->all;
        }
        unsigned good=0;
        for (unsigned w=possible; w;w&=w-1) {
            int i=countr_zero(w);
            State state=a;
            stop=proof_nodes+middle_budget;
            if (extended[i].accepts(state,Queue{extended[i].used})) good|=1u<<i;
        }
        if (!good) continue;
        ++mid_count;
        for (Word k:kernels) visit(y^k,good);
    }
}

void scan_list(const string& path,Word a,Word b) {
    auto t=chrono::steady_clock::now();
    ifstream input(path);
    Word x;
    assert(input && a<b);
    for (Word i=0;i<b;i++) {
        input>>x;
        assert(input && x<(Word(1)<<(dim-hidden)));
        if (i>=a) complete(x);
    }
    cout<<"done "<<label<<" "<<a<<" "<<b<<" "<<represented<<" "<<first_count<<" "<<mid_count
        <<" "<<evaluated<<" "<<third_count<<" "<<tried_full<<" "<<tried_w<<" "<<hits
        <<" "<<proof_nodes<<" "<<nodes<<" "
        <<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
}
} // namespace
int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc==8);
    read_input();
    prep(argv[1]);
    setup();
    initial_budget=stoull(argv[5]);
    middle_budget=stoull(argv[6]);
    final_budget=stoull(argv[7]);
    scan_list(argv[2],stoull(argv[3]),stoull(argv[4]));
}
