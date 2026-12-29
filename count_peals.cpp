// Count the two paths left after removing the two singles. See two-singles.md.
// The loose sources are numbered 3*n, 3*n+1. For each free Q-set the
// three next choices on P and on B permute the same three destinations.
#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <utility>
#include <string>
#include <vector>

using namespace std;

struct Run {
    int dest, len, marks;
};
istream &operator>>(istream &in, Run &r) {
    return in >> r.dest >> r.len >> r.marks;
}
struct Totals {
    long long n[4]{};
};
using Bits = uint64_t;
using Count = long long;

map<array<int,3>,Totals> counts;
map<array<int,3>,Count> lengths;
array<Run,2> start;
Run edge[60][2];
int cases[6];

void one(int id, int filling, int fixed, int n) {
    assert(0 < id && id <= 5 && (n==19 || n==20));
    assert(filling==cases[id]++);
    int a=3*n;
    Bits goal=(Bits{1}<<a)-1;
    assert(cin >> start[0] >> start[1]);
    for(int i=0;i<a;i++) assert(cin >> edge[i][0] >> edge[i][1]);
    // Check that each state has exactly one incoming run for any set of
    // choices and that the attached lengths and marks are unambiguous.
    Bits all=0;
    Run attached[62];
    auto add = [&](Run r) {
        assert(0<=r.dest && r.dest<a+2 && 1<=r.len && r.len<=840);
        assert(0<=r.marks && r.marks<4);
        assert(!(all >> r.dest & 1));
        all |= Bits{1}<<r.dest;
        attached[r.dest]=r;
    };
    for (auto r:start) add(r);
    for (int i=0;i<a;i++) add(edge[i][0]);
    assert(all==(Bits{1}<<(a+2))-1);
    int size=0, marks=0;
    for(int i=0;i<a+2;i++){
        size+=attached[i].len;
        assert(!(marks & attached[i].marks));
        marks |= attached[i].marks;
    }
    assert(size==840 && marks==(n==20?3:0));
    for(int i=0;i<a;i+=3){
        Bits s[2]{};
        for(int j=i;j<i+3;++j) for(int c=0;c<2;++c){
            auto r=edge[j][c];
            assert(0<=r.dest && r.dest<a+2);
            s[c]|=Bits{1}<<r.dest;
            assert(r.len==attached[r.dest].len && r.marks==attached[r.dest].marks);
        }
        assert(s[0]==s[1]);
    }

    // A circuit of one or two free vertices would be separate from
    // both paths. Exclude all masks that give such a circuit.
    vector<pair<unsigned,unsigned>> banned;
    for(int i=0;i<a;++i) for(int c=0;c<2;++c){
        int j=edge[i][c].dest;
        if(j<i || j>=a) continue;
        unsigned one=1u<<(i/3);
        if(j==i) banned.emplace_back(one,c*one);
        else for(int d=0;d<2;++d) if(edge[j][d].dest==i && (i/3!=j/3 || c==d)){
            unsigned two=1u<<(j/3);
            banned.emplace_back(one|two,c*one|d*two);
        }
    }
    for(unsigned mask=0;mask<1u<<n;++mask){
        bool ok=true;
        for(auto [required,bits]:banned)
            if((mask & required)==bits){ok=false;break;}
        if(!ok) continue;
        int end[2], steps[2]{}, used[2]{};
        Bits taken=0;
        for(int j=0;j<2;++j){
            auto r=start[j];
            int k;
            while(true){
                steps[j]+=r.len;
                used[j]|=r.marks;
                k=r.dest;
                if(k>=a) break;
                // No path from an unmatched start can enter a circuit.
                assert(!(taken >> k & 1));
                taken|=Bits{1}<<k;
                r=edge[k][(mask>>(k/3))&1];
            }
            end[j]=k;
        }
        if(taken!=goal) continue;
        assert(steps[0]+steps[1]==840 && end[0]==a && end[1]==a+1);
        int joins=used[0]; // Which of the two marked calls are on path 0?
        int q=popcount(mask), b=fixed+3*q;
        ++counts[{id,b,q}].n[joins];
        ++lengths[{id,b,min(steps[0],steps[1])}];
        if(b==(n==20?392:393))
            cout<<"word "<<id<<' '<<filling<<' '<<mask<<' '<<joins<<'\n';
    }
}

// Kind 21 has twenty independent changes, each rerouting ten sources.
// Only the four-block settings can matter. Return the partition to
// Python for the check of which blocks the two local changes meet.
void four_blocks() {
    array<int,840> base, component;
    for(auto &v:base) assert(cin>>v);
    array<array<pair<int,int>,10>,20> changes;
    for(auto &move:changes) for(auto &[k,v]:move) assert(cin>>k>>v);
    cin>>ws;
    assert(cin.eof());
    int n4=0;
    for(int mask=0;mask<(1<<20);++mask){
        auto g=base;
        for(int i=0;i<20;++i) if(mask>>i&1)
            for(auto [k,v]:changes[i]) g[k]=v;
        component.fill(-1);
        int n=0;
        for(int i=0;i<840 && n<5;++i){
            if(component[i]!=-1) continue;
            int k=i;
            do {
                assert(k>=0 && k<840 && component[k]==-1);
                component[k]=n;
                k=g[k];
            }while(k!=i);
            ++n;
        }
        assert(n>=4);
        if(n==4){
            ++n4;
            cout<<mask<<' ';
            for(int k:component) cout<<k;
            cout<<'\n';
        }
    }
    assert(n4==1849);
}

int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if(argc==2 && string(argv[1])=="--four"){ four_blocks(); return 0; }
    assert(argc==1);
    int id,filling,b,n;
    while(cin>>id>>filling>>b>>n) one(id,filling,b,n);
    assert(cin.eof() && cases[1]==0 && cases[2]==1024 && cases[3]==0);
    assert(cases[4]==1024 && cases[5]==1024);
    for(auto [key,tot]:counts) {
        auto [j,k,q]=key;
        cout<<"by_calls "<<j<<' '<<k<<' '<<q;
        for(auto c:tot.n)cout<<' '<<c;
        cout<<'\n';
    }
    for(auto [key,num]:lengths){
        auto [j,k,d]=key;
        cout<<"by_gap "<<j<<' '<<k<<' '<<d<<' '<<num<<'\n';
    }
    cout<<"end\n";
}
