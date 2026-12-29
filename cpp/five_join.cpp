// Join the projections for the two bells fixed by a five-cycle.
// Reads the sorted survivors of five_sections.cpp and the W or M input
// for five_join.py. The surviving fields get an unrestricted exact test.
#define ERIN_TRIPLE
#include "paired_actions.cpp"
#include <fstream>
#include <map>

namespace {
constexpr int shift=17;
constexpr Word lowmask=(Word(1)<<shift)-1;
constexpr Mask visible=(Mask(1)<<50)-1;
struct Row { Word key=0, bits=0; };
Row pivots[30];
vector<Word> nullspace{0};
vector<Word> representatives;
map<Word,vector<Word>> buckets;
Word covered=0, examined=0, pairs=0, tries=0;
bool second,full_mode;

Word act(int i,Word x) { return to_original(images[i].change,x); }
Word swap_bells(Word x) { return act(4,x); }

// When x is fixed, the 17 low bits can vary. The change in the
// opposite projection has rank 13, leaving four free coordinates.
Row reduce(Row v) {
    for (int b=29;b>=0;--b) if ((v.key>>b&1) && pivots[b].key) {
        v.key^=pivots[b].key;
        v.bits^=pivots[b].bits;
    }
    return v;
}

void prepare_join(const string& file) {
    assert(label==82 && dim==47 && images.size()==8 && edges.size()==1008);
    second=jobs.size()==1;
    if (second) assert(jobs[0].job==126);
    else {
        assert(jobs.size()==126);
        for (int i=0;i<126;++i) assert(jobs[i].job==i);
    }
    for (int j=0;j<47;++j) {
        Word x=Word(1)<<j;
        assert(swap_bells(swap_bells(x))==x);
        if (j>=shift) continue;
        for (int i=0;i<4;++i) assert(act(i,x)<=lowmask);
        Row a=reduce({swap_bells(x)>>shift,x});
        if (a.key) {
            int k=63-countl_zero(a.key);
            assert(k<30 && !pivots[k].key);
            pivots[k]=a;
        } else {
            int n=nullspace.size();
            for (int i=0;i<n;++i) nullspace.push_back(nullspace[i]^a.bits);
        }
    }
    assert(nullspace.size()==16);
    for (Word a:nullspace) {
        assert(a<=lowmask && swap_bells(a)<=lowmask);
        auto v=value(raw,a);
        for (int c=0;c<50;++c) assert(v[c]==raw[0][c]);
    }
    ifstream f(file);
    assert(f);
    Word x;
    while (f>>x) {
        assert(x<(Word(1)<<30) && (representatives.empty() || representatives.back()<x));
        representatives.push_back(x);
        vector<Word> orbit;
        for (int i=0;i<4;++i) {
            Word y=act(i,x<<shift)>>shift;
            assert(y>=x);
            if (find(orbit.begin(),orbit.end(),y)!=orbit.end()) continue;
            orbit.push_back(y);
            buckets[reduce({y,0}).key].push_back(y);
        }
        assert(4%orbit.size()==0);
    }
    assert(f.eof());
}

void full_trial(Word n) {
    Field v=value(raw,n);
    State start;
    for (int c=0;c<cubes;++c) {
        active[c]=&table[v[c]];
        start[c]=active[c]->all;
    }
    ++tries;
    State hit=start;
    if (!search(hit,Queue{all_cubes})) return;
    ++hits;
    cout<<"hit 127 "<<to_original(original,n)<<" 0";
    for (int c=0;c<cubes;++c) {
        const auto& src=*active[c];
        int k=first(hit[c]);
        cout<<" "<<src.encoding[k];
        for (int j=0;j<12;++j)
            reference[c][j]=int((src.parity>>j)&1) + ((src.slot[j].small>>k&1)?0:2);
    }
    cout<<endl;
    exclude_reference=true;
    if (search(start,Queue{all_cubes})) {
        cout<<"additional "<<to_original(original,n);
        for (int c=0;c<cubes;++c)
            cout<<" "<<active[c]->encoding[first(start[c])];
        cout<<endl;
        exit(3);
    }
    exclude_reference=false;
}

void visit(Word n,const Flags& allowed) {
    Word orbit[8];
    int total=0;
    for (int i=0;i<8;++i) {
        Word y=act(i,n);
        if (y<n) return;
        if (find(orbit,orbit+total,y)==orbit+total) orbit[total++]=y;
    }
    assert(total && 8%total==0);
    covered+=total;
    ++examined;
    if (full_mode) {
        full_trial(n);
        return;
    }
    if (second) {
        // M need not have *any* of the W link restrictions outside
        // the two sections. Test each extension on the original M data.
        const auto& a=jobs.front();
        for (int i=0;i<total;++i) {
            Word t=to_original(original,orbit[i]);
            ++tries;
            trial(a.job,t,value(a.columns,t));
        }
        return;
    }
    if (allowed.none()) return;
    Flags pass=filter(value(raw,n),all_cubes,allowed);
    if (!pass.any()) return;
    int seen=0;
    for (int i=0;i<8;++i) {
        Word u=act(i,n);
        if (find(orbit,orbit+seen,u)!=orbit+seen) continue;
        assert(u==orbit[seen++]);
        Word t=to_original(original,u);
        for (int j=0;j<126;++j) if (pass.test(images[i].pairs[j])) {
            const auto& a=jobs[j];
            ++tries;
            trial(a.job,t,value(a.columns,t));
        }
    }
    assert(seen==total);
}

void scan(int a,int b) {
    assert(0<=a && a<b && b<=int(representatives.size()));
    auto start=chrono::steady_clock::now();
    Flags any;
    any.set();
    for (int i=a;i<b;++i) {
        Word x=representatives[i];
        Word left=swap_bells(x<<shift)>>shift;
        auto it=buckets.find(reduce({left,0}).key);
        if (it==buckets.end()) continue;
        for (Word y:it->second) {
            if (y<x) continue; // the swapped field comes first
            Row u=reduce({y^left,0});
            assert(!u.key);
            Word n=(x<<shift)^u.bits;
            ++pairs;
            Flags allowed;
            if (!second && !full_mode) allowed=filter(value(raw,n),visible,any);
            for (Word l:nullspace) {
                assert(((n^l)>>shift)==x && (swap_bells(n^l)>>shift)==y);
                visit(n^l,allowed);
            }
        }
    }
    cout<<"done "<<(full_mode?"F":second?"M":"W")<<" "<<a<<" "<<b<<" "<<pairs<<" "<<examined<<" "
        <<covered<<" "<<tries<<" "<<hits<<" "<<proof_nodes<<" "<<nodes<<" "
        <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
} // namespace

int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (argc>1 && string(argv[argc-1])=="--full") {full_mode=true;--argc;}
    assert(argc==3 || argc==5);
    read_input();
    limit_per_test=stoull(argv[2]);
    prepare_join(argv[1]);
    assert(!full_mode || !second);
    int start=argc==5 ? stoi(argv[3]) : 0;
    int end=argc==5 ? stoi(argv[4]) : int(representatives.size());
    scan(start,end);
}
