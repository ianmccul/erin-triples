// Distances to repeated plans among the known open extents and
// the 5,002s obtained by shortening them. See repeat-distance.md.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>

namespace {
using namespace std;
using Count = int64_t;
using Call = unsigned char;
constexpr int N = 840;
int next_arc[N][2], pack[60][2], qmask, copies;
int len[2], offset[N], part[N];
Call sequence[2][2*N], word[N];
vector<pair<int,int>> cuts;
Count total=0, cycles=0, tested=0, lifted=0;
Count short_bobs[2][N]{}, open_bobs[N]{};
Count distances[2][8][N]{};
struct Best {
    int distance=N;
    string text;
    void add(int d, const Call* w, int length) {
        if (d>=distance) return;
        distance=d;
        text.clear();
        for (int i=0; i<length; ++i) text+=w[i]?'B':'P';
    }
};
Best best[2][8][N], section[2][8];
bool mirrors=false;
#include "reverse_scan.hpp"

void read_graph() {
    int mask;
    cin>>mask>>copies;
    for (int i=0; i<N; ++i) {
        cin>>next_arc[i][0]>>next_arc[i][1];
        assert(0<=next_arc[i][0] && next_arc[i][0]<N);
        assert(0<=next_arc[i][1] && next_arc[i][1]<(i<60?N:2));
    }
    for (int i=0; i<60; ++i) for (int c=0;c<2;++c) {
        int j=next_arc[i][c], v=0;
        while (j>=60) {j=next_arc[j][0]; ++v; assert(v<=780);}
        pack[i][c]=j;
    }
    int n;
    cin>>n;
    assert(cin && 0<n && n<300);
    cuts.resize(n);
    for (auto &[x,y]:cuts) {
        cin>>x>>y;
        assert(cin && x!=y && 0<=x && x<N && 0<=y && y<N);
        assert((x>=60 && y>=60 && next_arc[x][1]==next_arc[y][1])
               || (x<60 && y<60 && x/3==y/3));
    }
}

// A column of the repeated plan costs the smaller of its two tallies.
template<int n, int p> void measure(const Call* w, int calls) {
    constexpr int gap=(n==839), width=(n+gap)/p;
    static_assert(width*p==n+gap);
    int d=0;
    if constexpr (p<=7) {
        for (int i=0; i<width-gap; ++i) {
            Call b=0;
            for (int j=0; j<p; ++j) b+=w[i+width*j];
            d+=min(b,Call(p-b));
        }
        if constexpr (gap) {
            int b=0;
            for (int j=0; j<p-1; ++j) b+=w[width-1+width*j];
            d+=min(b,p-1-b);
        }
    } else {
        static_assert(!gap && p==139);
        int b[width]{};
        for (int j=0;j<p;++j) for (int i=0;i<width;++i) b[i]+=w[i+width*j];
        for (int x:b) d+=min(x,p-x);
    }
    constexpr int slot=p==139?0:p;
    distances[gap][slot][d]+=copies;
    best[gap][slot][calls].add(d,w,n);
    if constexpr (p<=7) {
        // Ignore the entire column containing the short group or the gap.
        Call diff[width]{};
        for (int j=1; j<p; ++j) for (int i=1-gap;i<width-gap;++i)
            diff[i]|=w[i]^w[i+width*j];
        // Skip ahead once a mismatch breaks a proposed improvement.
        auto &s=section[gap][slot];
        int record=(s.distance==N ? -1 : width-s.distance);
        int end=width-gap;
        int best_run=record;
        for (int i=1-gap; i+best_run<end;) {
            int k=i+best_run;
            while (k>=i && !diff[k]) --k;
            if (k>=i) { i=k+1; continue; }
            int j=i+best_run+1;
            while (j<end && !diff[j]) ++j;
            best_run=j-i;
            i=j+1;
        }
        if (best_run>record) s.add(width-best_run,w,n);
    }
}

void shorten(bool reversed,int calls) {
    auto get=[&](int i){return word[reversed ? 838-i : i];};
    if (get(0) || get(1)!=get(835) || get(836) || !get(837) || !get(838)) return;
    Call small[834];
    small[0]=1-get(1);
    for (int j=1; j<834; ++j) small[j]=get(j+1);
    calls-=1+3*get(1);
    short_bobs[get(1)][calls]+=copies;
    lifted+=copies;
    if (mirrors) {
        reflection<834>(small,calls);
        intervals<834>(small,calls);
        return;
    }
    measure<834,2>(small,calls);
    measure<834,3>(small,calls);
    measure<834,139>(small,calls);
}

void scan(int j) {
    int calls=0;
    for (int block=0;block<=1;block++) {
        int x=block?j:0, start=x, n=0;
        auto line=sequence[block];
        do {
            part[x]=block; offset[x]=n;
            int c;
            if (x<60) {
                c=qmask>>(x/3)&1;
                x=next_arc[x][c];
            } else {
                c=next_arc[x][1];
                x=next_arc[x][0];
            }
            line[n++]=c;
            calls+=c;
        } while (x!=start);
        memcpy(line+n,line,n);
        len[block]=n;
    }
    assert(len[0]+len[1]==N && calls%3==0);
    cycles+=copies;
    for (auto [x,y]:cuts) {
        if (part[x]==part[y] || (x<60 && (qmask>>(x/3)&1))) continue;
        int i=part[x], k=1-i, m=len[i], n=len[k];
        int c=sequence[i][offset[x]];
        int bobs=calls+1-3*c;
        ++tested;
        total+=copies;
        open_bobs[bobs]+=copies;
        // Rotate to start just after x. Its call changes. Omit the call at y.
        memcpy(word,sequence[i]+offset[x]+1,m);
        word[m-1]^=1;
        memcpy(word+m,sequence[k]+offset[y]+1,n-1);
        if (mirrors) {
            reflection<839>(word,bobs);
            intervals<839>(word,bobs);
        } else {
            measure<839,2>(word,bobs);
            measure<839,3>(word,bobs);
            measure<839,5>(word,bobs);
            measure<839,7>(word,bobs);
        }
        shorten(false,bobs);
        shorten(true,bobs);
    }
}

void report() {
    cout<<"complete "<<cycles<<" "<<total<<" "<<tested<<" "<<lifted<<endl;
    assert(total==973745480 && cycles==37655176);
    for (int i=0;i<N;i++) {
        if (open_bobs[i]) cout<<"bobs 839 "<<i<<" "<<open_bobs[i]<<"\n";
        for (int c=0;c<2;++c) if (short_bobs[c][i])
            cout<<"short "<<1-c<<" "<<i<<" "<<short_bobs[c][i]<<"\n";
    }
    if (mirrors) interval_report();
    for (int k=0;k<2;k++) for (int p:{2,3,5,7,0,1}) for (int i=0;i<N;i++) {
        if (mirrors ? p>=2 : p==1) continue;
        int n=k?839:834, power=(mirrors || p)?p:139;
        int width=mirrors?N:(n+k)/power;
        if (i==0 && section[k][p].distance<N)
            cout<<"same "<<n<<" "<<power<<" "<<width-section[k][p].distance
                <<" "<<section[k][p].text<<"\n";
        if (distances[k][p][i])
            cout<<"score "<<n<<" "<<power<<" "<<i<<" "<<distances[k][p][i]<<"\n";
        auto &u=best[k][p][i];
        if (u.distance<N) cout<<"best "<<n<<" "<<power<<" "<<i<<" "<<u.distance<<" "<<u.text<<"\n";
    }
}
} // namespace

int main(int argc,char **argv) {
    if (argc==2 && string(argv[1])=="--reflections") mirrors=true;
    else if (argc!=1) return 2;
    int cases;cin>>cases;
    assert(cases==72);
    for (int k=0;k<cases;k++) {
        read_graph();
        for (qmask=0;qmask<(1<<20);++qmask) {
            uint64_t left=(1ULL<<60)-1;
            int i=0;
            do {
                left^=1ULL<<i;
                i=pack[i][qmask>>(i/3)&1];
            } while (i);
            assert(left);
            int j=countr_zero(left);
            i=j;
            do {
                left^=1ULL<<i;
                i=pack[i][qmask>>(i/3)&1];
            } while (i!=j);
            if (!left) scan(j);
        }
        cerr<<k+1<<" "<<cycles<<" "<<total<<" "<<tested<<"\n";
    }
    report();
}
