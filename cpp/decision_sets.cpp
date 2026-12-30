// Join paths at the twenty Q-sets. No reductions by relabelling.
// Input from decision_sets.py. Each compressed path ends at one
// of the sixty rows at the free calling positions.
#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <vector>

namespace {
using namespace std;
// Optional list of the 20-bit settings giving single round 5,002s.
ofstream details;
using Set=uint64_t;
constexpr Set all=(Set(1)<<60)-1;
struct Cut {
    int a,b,change,source;
    unsigned must_be_plain;
    long long count=0;
};
struct Save {
    int a,b,i,j;
    Set old;
};
struct Search {
    int number,required,fixed;
    int next[2][60]{};
    int tail[60]{},head[60]{};
    Set path[60]{};
    long long covers=0, words=0, least_count=0;
    int least=999;
    unsigned witness=0;
    vector<Cut> cuts;

    void read() {
        cin>>required>>number>>fixed;
        assert(cin && (required==1 || required==2));
        for (auto& side:next) {
            Set mask=0;
            for (int& x:side) {
                cin>>x;
                assert(cin && 0<=x && x<60);
                mask|=Set(1)<<x;
            }
            assert(mask==all);
        }
        int n;
        cin>>n;
        assert(cin && n>=0 && n<=840 && (required==2 || !n));
        for (int k=0;k<n;++k) {
            int a,b,d,u,t;
            cin>>a>>b>>d>>u>>t;
            assert(cin && 0<=a && a<60 && 0<=b && b<60 && a!=b);
            assert(d==1 || d==-2);
            assert(0<=u && u<2520 && -1<=t && t<20);
            cuts.push_back({a,b,d,u,t<0 ? 0u : 1u<<t});
        }
        for (int i=0;i<60;++i) {
            head[i]=tail[i]=i;
            path[i]=Set(1)<<i;
        }
    }

    void add(int cost,unsigned pattern) {
        ++words;
        if (cost<least) {
            least=cost;
            least_count=0;
            witness=pattern;
        }
        least_count+=(cost==least);
    }

    void inspect(Set first,unsigned pattern) {
        ++covers;
        int bobs=fixed+3*popcount(pattern);
        if (required==1) {
            assert(first==all);
            add(bobs,pattern);
            if (details.is_open()) details<<' '<<pattern;
            return;
        }
        // Each potential cut names the source of the gap. If this
        // calling position and its partner lie on different circuits, crossing
        // their destinations joins the circuits into one open path.
        assert(first && first!=all);
        for (auto& c:cuts) {
            if ((pattern & c.must_be_plain) || !(((first>>c.a)^(first>>c.b))&1))
                continue;
            ++c.count;
            add(bobs+c.change,pattern);
        }
    }

    void visit(int depth,int closed,Set first,unsigned pattern) {
        if (depth==20) {
            // A lone circuit in the full test would be a peal.
            assert(closed==required);
            inspect(first,pattern);
            return;
        }
        if (closed>=required) return;
        int q=(number+7*depth)%20;
        for (int h=0;h<2;++h) {
            int cycles=closed,m=0;
            Set sub=first;
            Save changes[3];
            for (int i=3*q;i<3*q+3;++i) {
                int j=next[h][i];
                int a=head[i], b=tail[j];
                assert(tail[a]==i && head[b]==j);
                if (a==j) {
                    assert(b==i);
                    if (!cycles) sub=path[a];
                    ++cycles;
                } else {
                    changes[m++]={a,b,i,j,path[a]};
                    tail[a]=b;
                    head[b]=a;
                    path[a]|=path[j];
                }
            }
            if (cycles<=required)
                visit(depth+1,cycles,sub,pattern|(unsigned(h)<<q));
            while (m) {
                auto [a,b,i,j,old]=changes[--m];
                tail[a]=i;
                head[b]=j;
                path[a]=old;
            }
        }
    }

    void run() {
        read();
        if (required==1 && details.is_open()) details<<number;
        visit(0,0,0,0);
        if (required==1 && details.is_open()) details<<endl;
        cout<<required<<' '<<number<<' '<<covers<<' '<<words<<' '
            <<least<<' '<<least_count<<' '<<witness;
        long long total=0;
        for (auto& c:cuts) if (c.count) {
            cout<<' '<<c.source<<' '<<c.count;
            total+=c.count;
        }
        assert(required==1 || total==words);
        cout<<endl;
    }
};
}
int main(int argc,char** argv) {
    assert(argc==1 || argc==2);
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    if (argc==2) {
        details.open(argv[1]);
        assert(details);
    }
    int n;
    std::cin>>n;
    assert(std::cin && n>0);
    for (int i=0;i<n;++i) Search{}.run();
    std::cin>>std::ws;
    assert(std::cin.eof());
    if (details.is_open()) {details.close();assert(details);}
}
