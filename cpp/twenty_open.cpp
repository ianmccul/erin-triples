// Count the 20 intact passages and the three possible ways of splitting one.
// Input from twenty_open.py. Use C++20 with assertions enabled.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
namespace {
using namespace std;
using Bits=uint64_t;
struct Link { int to, bobs; };
struct Cut { int x, y, after, cost; };
int64_t totals[841][8]{},covers,words,ways[3];
void classify(int mult) {
    Link table[2][60];
    for (auto& side:table) {
        Bits seen=0;
        for (Link& e:side) {
            cin >> e.to >> e.bobs;
            assert(cin && e.to>=0 && e.to<60 && 0<=e.bobs && e.bobs<840);
            seen|=Bits(1)<<e.to;
        }
        assert(seen+1==(Bits(1)<<60));
    }
    int n;
    cin>>n;
    assert(cin && 0<=n && n<=840);
    vector<Cut> cuts(n);
    for (auto& [x,y,j,c]:cuts) {
        cin>>x>>y>>j>>c;
        assert(cin && x>=0 && x<60 && y>=0 && y<60 && x!=y);
        assert((j==0 || j==3 || j==4 || j==7) && (c==-2 || c==1));
    }
    for (int setting=0;setting<(1<<20);++setting) {
        Bits unused=(Bits(1)<<60)-1,second=0;
        int cycles=0,bobs=0;
        while (unused && cycles<2) {
            int j=countr_zero(unused);
            do {
                unused^=Bits(1)<<j;
                auto e=table[setting>>(j/3)&1][j];
                bobs+=e.bobs;
                j=e.to;
            } while (unused>>j&1);
            if (++cycles==1) second=unused;
        }
        assert(unused || cycles!=1);    // An ordinary peal would be a separate case.
        if (unused || cycles!=2) continue;
        covers+=mult;
        assert(bobs>=2 && bobs<840 && bobs%3==0);
        // Cross a double only if the two calls lie in different cycles.
        for (auto [x,y,j,c]:cuts) {
            if (((second>>x)^(second>>y))&1) {
                totals[bobs+c][j]+=mult;
                ways[c<0]+=mult;
                words+=mult;
            }
        }
        // At a full joint exactly two pairs straddle the two cycles.
        // Count them at the all-plain setting only, avoiding double counting.
        for (int i=0;i<20;++i) if (!(setting>>i&1)) {
            int k=second>>(3*i)&7;
            if (k && k!=7) {
                totals[bobs+1][0]+=2*mult;
                ways[2]+=2*mult;
                words+=2*mult;
            }
        }
    }
}
}
int main() {
    int n,weight=0;
    cin>>n;
    assert(cin && n==72);
    for(int i=0;i<n;++i) {
        int k;
        cin>>k;
        assert(cin && k>0 && k<=20);
        classify(k);
        weight+=k;
    }
    assert(weight==1024 && covers==37655176 && words==973745480);
    assert(ways[0]==264903720 && ways[1]==535686800 && ways[2]==173154960);
    for (int b=0;b<841;++b) {
        auto& t=totals[b];
        if (t[0]+t[3]+t[4]+t[7]==0) continue;
        cout<<b;
        for (int j:{0,3,4,7}) {
            assert(t[j]%10==0);
            cout<<" "<<t[j]/10;
        }
        cout<<"\n";
    }
}
