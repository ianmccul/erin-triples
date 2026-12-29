// Count all paths on the preprocessed sets of six starts from check_394.py.
// C++20, one process, no libraries. Leave assertions enabled.
#ifdef NDEBUG
#error This check needs assertions
#endif
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Bits=uint64_t;
constexpr Bits all=(Bits(1)<<60)-1;

struct Cut { int a,b,cost,split; };
long long totals[840][21][3][16],covers,settings;
int to[60][2];

Bits cycle(int x, unsigned mask) {
    Bits seen=0;
    int i=x;
    do {
        seen|=Bits(1)<<i;
        i=to[i][mask>>(i/3)&1];
    } while (i!=x);
    return seen;
}

void count_one(int weight,int base) {
    Bits seen[2]{};
    for (auto& row:to) for (int t=0;t<2;t++) {
        cin>>row[t];
        assert(cin && row[t]>=0 && row[t]<60);
        seen[t]|=Bits(1)<<row[t];
    }
    assert(seen[0]==all && seen[1]==all);
    // In a mixed setting each triple still uses the same destinations.
    for (int i=0;i<60;i+=3) {
        Bits s[2]{};
        for (int j=i;j<i+3;j++) for (int k=0;k<2;k++) s[k]|=Bits(1)<<to[j][k];
        assert(s[0]==s[1]);
    }
    int n;
    cin>>n;
    assert(cin && 0<=n && n<=840);
    vector<Cut> cuts(n);
    for (auto& [a,b,cost,j]:cuts) {
        cin>>a>>b>>cost>>j;
        assert(cin && 0<=a && a<60 && 0<=b && b<60);
        assert((cost==1 || cost==-2) && 0<=j && j<16);
    }
    settings+=weight;
    for (unsigned t=0;t<(1u<<20);t++) {
        Bits first=cycle(0,t);
        Bits rest=all^first;
        assert(rest); // A single circuit would be a peal.
        if (cycle(countr_zero(rest),t)!=rest) continue;
        covers+=weight;
        int q=popcount(t), bobs=base+3*q;
        assert(bobs>=2 && bobs<839 && !(bobs%3));
        for (auto [a,b,cost,j]:cuts)
            if (((first>>a)^(first>>b))&1)
                totals[bobs+cost][q][cost==-2][j]+=weight;
        // When a plain triple meets both circuits, two of its
        // three unordered pairs join them. The all-bob alternative
        // reconstructs the same open words. Never count them twice.
        for (int i=0;i<20;i++) if (!(t>>i&1)) {
            int v=first>>(3*i)&7;
            if (v && v!=7) totals[bobs+1][q][2][0]+=2*weight;
        }
    }
}

int main() {
    int n,w,b;
    cin>>n;
    assert(cin && n>0);
    while (n--) {
        cin>>w>>b;
        assert(cin && w>0 && b>=0);
        count_one(w,b);
    }
    cin>>ws;
    assert(cin.eof());
    long long paths=0;
    for (int c=0;c<840;c++)
        for (int q=0;q<=20;q++)
            for (int type=0;type<3;type++)
                for (int j=0;j<16;j++)
                    if (auto z=totals[c][q][type][j]) {
                        cout<<c<<" "<<q<<" "<<type<<" "<<j<<" "<<z<<"\n";
                        paths+=z;
                    }
    cout<<"end "<<settings<<" "<<covers<<" "<<paths<<"\n";
}
