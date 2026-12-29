// Enumerate Kind 21. Only a pair of bobs in distinct circuits can join them.
// The first line of input is the default successor for each of 840 suffixes.
// Each of the 20 exchanges changes ten successors. They are disjoint.
// A test is a pair of suffixes at which the call can be cut, together with
// the switches required on (ones) and off (zeros) for those bobs to occur.
#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>

struct Test { int a, b, ones, zeros; };
struct Entry { int count, mask, test; };
int main() {
    using namespace std;
    array<int,840> base;
    for (int &v : base) cin >> v;
    array<array<pair<int,int>,10>,20> changes;
    for (auto& move : changes)
        for (auto& [a,b] : move) cin >> a >> b;
    assert(cin);
    vector<Test> tests;
    Test t;
    while(cin >> t.a >> t.b >> t.ones >> t.zeros) tests.push_back(t);
    assert(cin.eof() && tests.size()==110);
    map<array<int,3>,Entry> out;
    int n4=0, joins=0, best=0, bestAll=0, masked=0;
    array<int,840> id{}, seen{}, len{};
    for(int m=0; m<(1<<20); ++m) {
        auto dst=base;
        for(int i=0;i<20;++i) if((m>>i)&1)
            for(auto [x,y]:changes[i]) dst[x]=y;
        int parts=0;
        for(int i=0;i<840;++i) if(seen[i]!=m+1) {
            int p=i, n=0;
            do {
                assert(seen[p]!=m+1);
                seen[p]=m+1;
                id[p]=parts;
                ++n;
                p=dst[p];
            } while(p!=i);
            assert(n<=393);
            len[parts++]=n;
        }
        assert(parts>=4);
        n4+=parts==4;
        bool used=false;
        for(int j=0;j<int(tests.size());++j) {
            auto [x,y,one,zero]=tests[j];
            if((m&(one|zero))!=one || id[x]==id[y]) continue;
            int z=len[id[x]]+len[id[y]];
            bestAll=max(z,bestAll);
            if(parts!=4) continue;
            used=true;
            ++joins;
            best=max(z,best);
            array<int,3> key{z};
            int k=1;
            for(int i=0;i<4;++i) if(i!=id[x] && i!=id[y]) key[k++]=len[i];
            if(key[1]>key[2]) swap(key[1],key[2]);
            auto &e=out[key];
            if(!e.count++) { e.mask=m; e.test=j; }
        }
        masked+=used;
    }
    cout<<"total "<<n4<<' '<<masked<<' '<<joins<<' '<<best*6<<' '<<bestAll*6<<' '<<out.size()<<'\n';
    for(auto [key,e]:out)
        cout<<"three "<<key[0]*6<<' '<<key[1]*6<<' '<<key[2]*6<<' '<<e.count<<' '<<e.mask<<' '<<e.test<<'\n';
}
