// Exhaust the low-weight leading columns of Erin differences.
// Input gives an extension to the other 30 groups for every even
// pattern in each of the 30 chosen groups, and two free extensions.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
#ifdef __BMI2__
#include <immintrin.h>
#endif

using namespace std;
using U = uint64_t;
using Clock = chrono::steady_clock;
Clock::time_point start_time;
double seconds() { return chrono::duration<double>(Clock::now()-start_time).count(); }

struct Word {
    U x[3] = {};
    int weight() const { return popcount(x[0])+popcount(x[1])+popcount(x[2]); }
    Word operator^(const Word &b) const {
        return {{x[0]^b.x[0], x[1]^b.x[1], x[2]^b.x[2]}};
    }
    void show() const {
        for (auto z : x) cout << ' ' << z;
    }
};
Word read_word() {
    Word a;
    for (auto &x : a.x) {
        cin >> x;
        assert(cin && x < (U(1)<<60));
        for (int i=0; i<60; i+=6) assert(!(popcount((x>>i)&63)&1));
    }
    return a;
}

constexpr int N = 30, LIMIT = 36;
struct Option {
    Word tail;
    int value = 0;
    int weight = 0;
};
Option opt[1024];
vector<int> at[N];
Word free_bits[4];
int path[6];
U tests[7] = {};

void init() {
    for (int i=0;i<N;i++) {
        int count = 0;
        for (int cost : {2,4,6}) for (int value=1;value<64;value++) {
            if (popcount(unsigned(value)) != cost) continue;
            const int key = (i<<5) | ++count;
            opt[key] = {read_word(), value, cost};
            at[i].push_back(key);
        }
        assert(count == 31);
    }
    free_bits[1] = read_word();
    free_bits[2] = read_word();
    free_bits[3] = free_bits[1]^free_bits[2];
    U a;
    assert(!(cin>>a));
}

void hit(int n, int w, const Word &tail) {
    Word head;
    for (int j=0;j<n;j++) {
        int pos=path[j]>>5;
        head.x[pos/10] ^= U(opt[path[j]].value) << (6*(pos%10));
    }
    if (head.weight()!=w) return; // overlap of the two partial lists
    if (head.weight()+tail.weight()==0) return;
    cout<<"hit "<<w+tail.weight();
    head.show();
    tail.show();
    cout<<'\n';
}

// Directly inspect every pattern of weight at most eight on the chosen
// groups, as well as the pattern of three fours.
void small(int i, int n, int cost, Word tail, bool fours) {
    if (!fours || cost==12) {
        tests[cost/2]+=4;
        for (auto g : free_bits) {
            Word v=tail^g;
            if (v.weight()+cost<=LIMIT) hit(n,cost,v);
        }
    }
    if (cost==(fours ? 12 : 8)) return;
    for (int j=i; j<N; j++) {
        for (int x : at[j]) {
            auto &p=opt[x];
            if (fours) {
                if (p.weight != 4) continue;
            } else if (cost+p.weight>8) break;
            path[n]=x;
            small(j+1,n+1,cost+p.weight,tail^p.tail,fours);
        }
    }
}

// Pack the indices of up to three nonempty groups in 30 bits.
struct Part {
    Word tail;
    uint32_t id;
    int cost;
};
vector<Part> parts;
int first[N+1];
constexpr int chunks = 1023;
void fill_parts(int i,int n,int cost,uint32_t id,Word tail) {
    if (cost>=4 && n<=2) parts.push_back({tail,id,cost});
    if (n==2 || cost==6) return;
    for(int j=i;j<N;j++) for(int x:at[j]) {
        auto &p=opt[x];
        if (p.weight+cost>6) break;
        fill_parts(j+1,n+1,cost+p.weight,id<<10|x,tail^p.tail);
    }
}

struct Link { uint32_t id; int next; };
vector<Link> links;
vector<int> bucket;
U sigmask[3];
int lane, other, shift_by;
inline int extract(U x,U sel) {
#ifdef __BMI2__
    return int(_pext_u64(x,sel));
#else
    U word=x, t=sel;
    int r=0,i=0;
    while(t) {
        r |= int((word>>countr_zero(t))&1) << i++;
        t &= t-1;
    }
    return r;
#endif
}
inline int signature(Word a) {
    int key=extract(a.x[lane],sigmask[lane]);
    if (lane!=other) key |= extract(a.x[other],sigmask[other])<<shift_by;
    return key;
}
void put(uint32_t id, Word val) {
    int &j=bucket[signature(val)];
    links.push_back({id,j});
    j=int(links.size())-1;
}

inline void probe(const Part &b) {
    int key=signature(b.tail);
    for (auto f : free_bits) {
        int j=bucket[key^signature(f)];
        if (j==-1) continue;
        auto v=b.tail^f;
        for (;j!=-1;j=links[j].next) {
            unsigned a=links[j].id;
            auto &u=opt[a&chunks], &s=opt[(a>>10)&chunks], &t=opt[a>>20];
            auto z=v^u.tail^s.tail^t.tail;
            int w=6+u.weight+s.weight+t.weight;
            if (z.weight()+w>LIMIT) continue;
            int n=0;
            for (unsigned c : {a,b.id})
                for (;c;c>>=10) path[n++]=int(c&chunks);
            hit(n,w,z);
        }
    }
}

void compare(int group, int mask) {
    // Among six consecutive groups, four are to vanish. In each
    // one it suffices to compare the first five of the six bits.
    fill_n(sigmask,3,0);
    lane=2;
    other=0;
    for (int i=0; i<6; i++) if (mask>>i&1) {
        int j=group*6+i;
        sigmask[j/10] |= U(31) << (6*(j%10));
        lane=min(lane,j/10);
        other=max(other,j/10);
    }
    shift_by=popcount(sigmask[lane]);
    assert(other-lane<=1 && shift_by+(lane==other ? 0 : popcount(sigmask[other]))==20);
    bucket.assign(1<<20,-1);
    links.clear();
    // Compare short parts of weight 4 or 6 with all parts of weight 6.
    for (int j=0;j<first[0];j++)
        put(parts[j].id,parts[j].tail);
    for (int j=0;j<first[0];j++) if (parts[j].cost==6) probe(parts[j]);
    for (int i=0;i<N;i++) {
        // When both parts use three groups of weight 2 each, put the
        // first three groups on the left and the last three on the right.
        if (i>=3) {
            int c=i-1;
            for(int u=0;u<c;u++) for(int v=u+1;v<c;v++)
            for(int x=(u<<5)+1;x<=(u<<5)+15;x++)
            for(int y=(v<<5)+1;y<=(v<<5)+15;y++)
            for(int z=(c<<5)+1;z<=(c<<5)+15;z++)
                put((x<<20)|(y<<10)|z,opt[x].tail^opt[y].tail^opt[z].tail);
        }
        for(int j=first[i];j<first[i+1];j++) probe(parts[j]);
    }
}

int main() {
    ios::sync_with_stdio(false);
    start_time=Clock::now();
    init();
    small(0,0,0,{},false);
    small(0,0,0,{},true);
    cout<<"small";
    for (U n:tests) cout<<' '<<n;
    cout<<'\n'<<flush;
    cerr<<"small "<<seconds()<<endl;
    parts.reserve(15000000);
    links.reserve(15000000);
    fill_parts(0,0,0,0,{});
    assert(parts.size()==294105);
    for(int u=0;u<N;u++) {
        first[u]=int(parts.size());
        for(int v=u+1;v<N;v++) for(int w=v+1;w<N;w++)
        for(int x=(u<<5)+1;x<=(u<<5)+15;x++)
        for(int y=(v<<5)+1;y<=(v<<5)+15;y++)
        for(int z=(w<<5)+1;z<=(w<<5)+15;z++)
            parts.push_back({opt[x].tail^opt[y].tail^opt[z].tail,
                              uint32_t((x<<20)|(y<<10)|z),6});
    }
    first[N]=int(parts.size());
    assert(first[N]-first[0]==13702500);
    // Ten or twelve on the chosen groups leaves at most thirteen
    // nonzero groups outside. Split the latter into five sets of six.
    for(int group=0;group<5;group++) {
        for (int t=0;t<64;t++) if (popcount(unsigned(t))==4) compare(group,t);
        cerr<<"group "<<group<<" "<<seconds()<<endl;
    }
    cerr<<"all "<<seconds()<<endl;
    cout<<"complete\n";
}
