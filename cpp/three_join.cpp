// Switch a single complete Q-set in each 5,002 of Weeks's design.
// List splits with two equal whole blocks sharing a circular calling.
// The elementary verification of selected examples is separate.
#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <tuple>
using namespace std;

namespace {
constexpr int N = 834;
int rowid[N], to[2][N], dest[2][60], span[2][60], first[2][60];
string fixed;
struct Stats {
    int count = 0, best = N+1, how_many = 0;
    string example;
    int q = -1, k = -1, c = -1;
    void add(int bobs, int trial, int bits, int triple, const string& w) {
        ++count;
        if (bobs < best) {
            best = bobs;
            how_many = 0;
            q = triple; k = trial; c = bits;
            example = w;
        }
        if (bobs == best) ++how_many;
    }
};
using Key = tuple<int,int,int,int,int>; // length, period, same, reverse, bob in whole touch
map<Key,Stats> result;
long long circuits, splits, pairs, matched;
set<pair<int,int>> distinct;
void candidate(int index, int t, int q, int length, int bobs) {
    // Reconstruct the three separate words without using any compression.
    int b = (t >> q) & 1;
    bool seen[N]{};
    string s[3];
    int k = 0;
    for (int i=3*q; i<3*q+3; ++i) {
        int v = i;
        bool short_block = false;
        string w;
        do {
            assert(!seen[v]);
            seen[v] = true;
            short_block |= rowid[v] == 0;
            int c = v < 60 ? (((t >> (v/3)) & 1) ^ (v/3 == q)) : (fixed[v] == 'B');
            w += "PB"[c];
            v = to[c][v];
        } while (v != i);
        if (short_block) s[2] = w;
        else {
            assert(k < 2 && int(w.size()) == length);
            s[k++] = w;
        }
    }
    assert(k == 2 && int(s[2].size()) == N-2*length);
    int r = 6*length;
    bool same = (s[0]+s[0]).find(s[1]) != string::npos;
    reverse(s[1].begin(), s[1].end());
    bool rev = (s[0]+s[0]).find(s[1]) != string::npos;
    ++pairs;
    if (!same && !rev) return;
    int period = (s[0]+s[0]).find(s[0], 1);
    ++matched;
    string w;
    int z = find(rowid,rowid+N,0)-rowid, i = z;
    assert(z < N);
    do {
        int c = i < 60 ? ((t >> (i/3)) & 1) : (fixed[i] == 'B');
        w += "PB"[c];
        i = to[c][i];
    } while (i != z);
    assert(w.size()==N && count(w.begin(),w.end(),'B')==bobs);
    distinct.emplace(index,t);
    if (bobs==393) cout << "minimum " << r << ' ' << q << ' ' << w << '\n';
    result[{r,period,same,rev,b}].add(bobs,index,t,q,w);
}

void test(int index) {
    cin >> fixed;
    assert(fixed.size() == N);
    for (int &v : rowid) cin >> v;
    assert(count(rowid,rowid+N,0)==1);
    for (int b=0; b<2; ++b) {
        bool used[N]{};
        for (int i=0; i<N; ++i) {
            int& v = to[b][i];
            cin >> v;
            assert(cin && 0<=v && v<N && !used[v]);
            used[v] = true;
            if (b) assert((i<60) == (v!=to[0][i]));
        }
    }
    int covered = 0;
    for (int i=0; i<60; ++i) for (int b=0; b<2; ++b) {
        int t = i/3*3;
        assert(find(to[0]+t,to[0]+t+3,to[b][i]) != to[0]+t+3);
        int v=i, len=0, one=-1;
        do {
            if (rowid[v]==0) one=len;
            ++len;
            v=to[b][v];
        } while (v>=60);
        dest[b][i]=v; span[b][i]=len; first[b][i]=one;
        if (!b) covered+=len;
    }
    assert(covered<=N);
    if (covered<N) return;

    int next[60], width[60], root[60], rank[60];
    copy(dest[0],dest[0]+60,next);
    copy(span[0],span[0]+60,width);
    copy(first[0],first[0]+60,root);
    int fixed_bobs = count(fixed.begin()+60,fixed.end(),'B');
    for (int u=0; u<(1<<20); ++u) {
        int t=u^(u>>1);
        if (u) {
            int k=countr_zero(unsigned(u)), b=(t>>k)&1;
            for (int j=3*k; j<3*k+3; ++j) {
                next[j]=dest[b][j]; width[j]=span[b][j]; root[j]=first[b][j];
            }
        }
        int n=0,v=0;
        do { v=next[v]; ++n; } while (v!=0);
        if (n!=60) continue;
        ++circuits;
        int step=0, z=-1;
        do {
            rank[v]=step;
            if (root[v]>=0) z=step+root[v];
            step+=width[v]; v=next[v];
        } while (v!=0);
        assert(step==N && z>=0);
        for (int q=0; q<20; ++q) {
            // In cyclic order a,b,c, a split reconnects b to the old
            // successor of a, c to that of b, and a to that of c.
            int a=3*q,b=a+1,c=b+1;
            if (rank[b]<rank[a]) swap(a,b);
            if (rank[c]<rank[b]) swap(b,c);
            if (rank[b]<rank[a]) swap(a,b);
            int alt=1-((t>>q)&1);
            if (dest[alt][b]!=next[a]) continue;
            assert(dest[alt][c]==next[b] && dest[alt][a]==next[c]);
            ++splits;
            int x=rank[b]-rank[a], y=rank[c]-rank[b], h=N-x-y;
            // The stretched intervals are open at their first source
            // and closed at their last. The short group occurs at z.
            int l,r;
            if (z>rank[a] && z<=rank[b]) { l=y; r=h; }
            else if (z>rank[b] && z<=rank[c]) { l=h; r=x; }
            else { l=x; r=y; }
            if (l==r) candidate(index,t,q,l,fixed_bobs+3*popcount(unsigned(t)));
        }
    }
}
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for (int k=0; k<512; ++k) test(k);
    cin >> ws;
    assert(cin.eof() && circuits==2670882);
    cout << "checked " << circuits << ' ' << splits << ' ' << pairs << ' ' << matched << ' ' << distinct.size() << '\n';
    for (auto [key,z] : result) {
        auto [length,period,same,rev,b] = key;
        cout << "join " << length << ' ' << period << ' ' << same << ' ' << rev << ' ' << b
             << ' ' << z.count << ' ' << z.best << ' ' << z.how_many << ' '
             << z.k << ' ' << z.c << ' ' << z.q << ' ' << z.example << '\n';
    }
}
