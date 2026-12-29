// Long passages rung in both directions in a true 5,002.
// The first connector contains only ordinary sixes, the second
// has the unique short group. See short-reverse.md.
#include "reverse_orbits.hpp"

namespace {
constexpr int H=184;
int limit, slack;
int omission[H][6];
int row[K+1];
using Omitted=array<Key,H>;
vector<unordered_map<int,Omitted>> hashes;
const Omitted &keys(int k,int z) {
    auto [it,fresh]=hashes[k].try_emplace(z);
    if (fresh) {
        const Type &t=types[k];
        for (int i=0;i<H;++i) {
            Key h=0;
            for (int s:omission[i]) h^=t.weight[relabel[z][s]];
            it->second[i]=h;
        }
    }
    return it->second;
}
void compare(const Type &t,int m,const Word &first,int n,int second,Key y,
             int short_at,int which,int z) {
    ++pairs_seen[m+n];
    Exact test;
    for (int s:omission[which]) if (!test.insert(t,relabel[z][s])) return;
    for (int i=0;i<=n;++i) if (!test.insert(t,relabel[second][path[i]])) return;
    int r=0;
    for (int i=0;i<=m;++i) {
        if (!test.insert(t,relabel[first.conjugator][sf[r]])) return;
        if (i<m) r=tr[r][(first.calls>>i)&1];
    }
    assert(r==first.end);
    if (!test.paired(t)) return;
    ++passed[m+n];
    string w=letters(y,n);
    w[short_at]=w[short_at]=='P'?'p':'b';
    cout<<put(names[r],"1325476")<<" "<<letters(first.calls,m)<<" "<<w
        <<" "<<names[relative[first.conjugator][second]]<<" "<<which<<"\n";
}
void finish(int m,int end,Key x) {
    ++enumerated[m];
    const Placement &p=place[end];
    const Type &t=types[p.type];
    if (t.odds>slack+8 || t.fixed>slack/2+8) return;
    for (int a:p.first) {
        Key index=0;
        for (int i=0;i<=m;++i) index^=t.weight[relabel[a][path[i]]];
        tables[m][p.type].words.emplace(index,Word{end,a,x});
    }
}
void lookup(int n,int end,Key y,int short_at) {
    const Placement &p=place[end];
    const Type &t=types[p.type];
    if (t.odds>slack+8 || t.fixed>slack/2+8) return;
    int m=2+(n&1);
    while (m+n<=slack && tables[m][p.type].words.empty()) m+=2;
    if (m+n>slack) return;
    int b=p.second;
    Key wanted=t.expected;
    for (int i=0;i<=n;++i) wanted^=t.weight[relabel[b][path[i]]];
    // z sends rounds to the actual start of the short group, in the
    // common labelling of the two connectors.
    int z=relative[inv[b]][row[short_at]];
    const auto &extra=keys(p.type,z);
    for (;m+n<=slack;m+=2) {
        const auto &words=tables[m][p.type].words;
        if (words.empty()) continue;
        for (int j=0;j<H;++j) {
            auto [it,last]=words.equal_range(wanted^extra[j]);
            for (;it!=last;++it) compare(t,m,it->second,n,b,y,short_at,j,z);
        }
    }
}
template<bool ordinary>
void visit(int n,int r,Key y,int short_at) {
    int s=sf[r];
    if (used[s]) return;
    row[n]=r;
    path[n]=s;
    bool different=n>=2 && ((y^(y>>(n-1)))&1);
    if constexpr(ordinary) {
        if (different) finish(n,r,y);
    } else {
        if (short_at>=0 && (short_at==0 || short_at==n-1 || different))
            lookup(n,r,y,short_at);
    }
    int max_len=slack-(ordinary?1:2);
    if (n<max_len) {
        used[s]=true;
        if (ordinary || short_at>=0 || n+1<max_len) {
            visit<ordinary>(n+1,tr[r][0],y,short_at);
            visit<ordinary>(n+1,tr[r][1],y|(Key(1)<<n),short_at);
        }
        if (!ordinary && short_at<0) {
            visit<ordinary>(n+1,tr[r][2],y,n);
            visit<ordinary>(n+1,tr[r][3],y|(Key(1)<<n),n);
        }
        used[s]=false;
    }
}
} // namespace

int main(int argc,char **argv) {
    assert(argc==2);
    limit=stoi(argv[1]);
    slack=834-2*limit;
    assert(4<=slack && slack<=24);
    init();
    hashes.resize(types.size());
    map<string,int> index;
    for (int s=0;s<S;++s) index.emplace(suffix[s],s);
    string name;
    for (auto &v:omission) for (int &s:v) {
        cin>>name;
        assert(cin);
        s=index.at(name);
    }
    assert(!(cin>>name));
    visit<true>(0,0,0,-1);
    visit<false>(0,0,0,-1);
    for (int k=4;k<=slack;k+=2)
        cerr<<417-k/2<<" "<<pairs_seen[k]<<" "<<passed[k]<<"\n";
}
