// For each two-circuit cover, cross each permissible pair and score
// the resulting open path against the closest round 5,002.
// Build without NDEBUG. See decision_score.py and decision-sets.md.
#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <fstream>
#include <iostream>
#include <sstream>
#include <vector>
using namespace std;

namespace {
constexpr int width=1<<20;
using Byte=unsigned char;
vector<Byte> distance_to_round[1024];
int limit;
long long hist[26][841],joint[26][26],total,parents;
int perm[20][20],lowpart[20][1024],highpart[20][1024];

void build(const string& file) {
    ifstream in(file);
    assert(in);
    string line;
    long long count=0,groups=0;
    while (getline(in,line)) {
        istringstream row(line);
        int i,x;
        row>>i;
        assert(row && 0<=i && i<1024 && distance_to_round[i].empty());
        auto& d=distance_to_round[i];
        d.resize(width,21);
        ++groups;
        while (row>>x) {
            assert(0<=x && x<width && d[x]==21);
            d[x]=0;
            ++count;
        }
        assert(row.eof());
        // After processing bits 0 through j the distance is exact
        // among words agreeing on the remaining high bits.
        for (int m=1;m<width;m*=2)
            for (int x=0;x<width;x+=2*m)
                for (int y=x;y<x+m;++y) {
                    Byte a=d[y],b=d[y+m];
                    d[y]=min(a,Byte(b+1));
                    d[y+m]=min(b,Byte(a+1));
                }
        assert(*max_element(d.begin(),d.end())<=20);
    }
    assert(in.eof() && groups==512 && count==2670882);
}

void read_perms() {
    for (int h=0;h<20;++h) {
        int m=0;
        for (int j=0;j<20;++j) {
            int t;
            cin>>t;
            assert(cin && 0<=t && t<20);
            perm[h][t]=1<<j;
            m|=1<<t;
        }
        assert(m==width-1);
        for (int i=1;i<1024;++i) {
            int l=i&(i-1), b=countr_zero(unsigned(i));
            lowpart[h][i]=lowpart[h][l]|perm[h][b];
            highpart[h][i]=highpart[h][l]|perm[h][10+b];
        }
    }
}

struct Cut {
    int a,b,delta,source,q;
    unsigned plain;
};
struct Option {
    int lower,i,h,extra;
    vector<int> price;
};
struct Test {
    int id,weight,fixed,n;
    int next[2][60];
    vector<Cut> cuts;
    vector<Option> options;
    long long words=0,over=0,covers=0;
    int worst=0;
    unsigned example=0;
    int gap=-1;
    // Compute a whole circuit of the permutation on the 60 free rows.
    unsigned long long circuit(int x,unsigned setting) const {
        unsigned long long seen=0;
        int k=x;
        do {
            seen|=1ULL<<k;
            k=next[setting>>(k/3)&1][k];
        } while (k!=x);
        return seen;
    }
    void read() {
        cin>>id>>weight>>fixed>>n;
        assert(cin && 0<=id && id<1024 && weight>0 && 10%weight==0);
        assert(0<=fixed && fixed<=780 && n>0 && n<=840);
        for (auto& dest:next) {
            unsigned long long have=0;
            for (int& x:dest) {
                cin>>x;
                assert(cin && 0<=x && x<60);
                have|=1ULL<<x;
            }
            assert(have==(1ULL<<60)-1);
        }
        cuts.resize(n);
        for (auto& c:cuts) {
            cin>>c.a>>c.b>>c.delta>>c.source>>c.q;
            assert(cin && 0<=c.a && c.a<60 && 0<=c.b && c.b<60 &&
                   c.a!=c.b && (c.delta==-2 || c.delta==1));
            assert(-1<=c.q && c.q<20);
            c.plain=c.q<0 ? 0u : (1u<<c.q);
        }
        int k;
        cin>>k;
        assert(cin && k>=0 && k<=10240);
        options.resize(k);
        int last=0;
        for (auto& a:options) {
            cin>>a.lower>>a.i>>a.h>>a.extra;
            assert(cin && a.extra>=0 && a.extra<=834);
            assert(cin && a.lower>=last && a.lower<=limit &&
                   0<=a.i && a.i<1024 && !distance_to_round[a.i].empty());
            assert(0<=a.h && a.h<20);
            last=a.lower;
            a.price.resize(n);
            for (int& p:a.price) {
                cin>>p;
                assert(cin && p>=a.lower && p<=774);
            }
            assert(*min_element(a.price.begin(),a.price.end())==a.lower);
        }
    }

    void score(unsigned t,unsigned long long cycle) {
        int idx[840],best[840],steps[840],m=0;
        for (int j=0;j<n;++j) {
            auto& c=cuts[j];
            if ((t&c.plain) || !(((cycle>>c.a)^(cycle>>c.b))&1)) continue;
            idx[m]=j;
            best[m]=steps[m]=limit+1;
            ++m;
        }
        if (!m) return;
        int largest=limit+1;
        for (const auto& a:options) {
            if (a.lower>=largest) break;
            const auto& d=distance_to_round[a.i];
            int u=lowpart[a.h][t&1023]|highpart[a.h][t>>10];
            int ordinary=3*d[u];
            // At a triple split by the gap the open path has one P,
            // one B and one missing. Either setting loses two. Thus
            // we can ignore the bit by trying both values.
            if (a.lower+ordinary-1>=largest) continue;
            largest=0;
            for (int e=0;e<m;++e) {
                int j=idx[e],q=cuts[j].q;
                int v=a.price[j]+ordinary;
                if (q>=0)
                    v=a.price[j]+2+min(ordinary,3*d[u^perm[a.h][q]]);
                best[e]=min(best[e],v);
                steps[e]=min(steps[e],v+a.extra);
                largest=max(largest,steps[e]);
            }
        }
        int cost=fixed+3*popcount(t);
        for (int e=0;e<m;++e) {
            int p=best[e],bobs=cost+cuts[idx[e]].delta;
            assert(0<=p && p<=limit+1 && 391<=bobs && bobs<=478 && bobs%3==1);
            hist[p][bobs]+=weight;
            assert(steps[e]>=p);
            joint[p][steps[e]]+=weight;
            if (p>=15 || (bobs==391 && p==6) || (bobs==394 && p==3))
                cout<<"sample "<<id<<' '<<t<<' '<<idx[e]<<' '<<bobs<<' '<<p<<'\n';
            ++words;
            over+=steps[e]>limit;
            if (p>worst) {
                worst=p;
                example=t;
                gap=idx[e];
            }
        }
    }

    void run() {
        read();
        for (unsigned t=0;t<width;++t) {
            auto a=circuit(0,t);
            auto remain=((1ULL<<60)-1)^a;
            assert(remain);
            if (circuit(countr_zero(remain),t)!=remain) continue;
            ++covers;
            score(t,a);
        }
        parents+=weight*covers;
        total+=weight*words;
        cout<<"case "<<id<<' '<<weight<<' '<<covers<<' '<<words
            <<' '<<worst<<' '<<over<<' '<<example<<' '<<gap<<endl;
    }
};
}

int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc==2);
    int n;
    cin>>limit>>n;
    assert(cin && 1<=limit && limit<=24 && n==136);
    build(argv[1]);
    read_perms();
    for (int i=0;i<n;++i) Test{}.run();
    cin>>ws;
    assert(cin.eof() && parents==37655176 && total==973745480);
    for (int p=0;p<=limit+1;++p)
        for (int b=0;b<=840;++b)
            if (hist[p][b]) {
                assert(hist[p][b]%10==0);
                cout<<"score "<<834-p<<' '<<b<<' '<<hist[p][b]/10<<'\n';
            }
    for (int p=0;p<=limit+1;++p)
        for (int v=p;v<=limit+1;++v)
            if (joint[p][v]) {
                assert(joint[p][v]%10==0);
                cout<<"steps "<<834-p<<' '<<5002-v<<' '<<joint[p][v]/10<<'\n';
            }
    cout<<"end "<<limit<<' '<<parents<<' '<<total/10<<endl;
}
