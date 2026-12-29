// Longer reverse-run search. See reverse-runs.md.
// The Python version is sufficient down through 412.
// Input L is the least length to test, not a presupposed bound.
#include "reverse_orbits.hpp"

namespace {
int smallest[2][16];
int limit, slack;
void compare(const Type &t,int m,const Word &first,int n,int second,Key y) {
    ++pairs_seen[m+n];
    if (m==n && letters(first.calls,m)>letters(y,n)) return;
    Exact check;
    for (int i=0;i<=n;++i) if (!check.insert(t,relabel[second][path[i]])) return;
    int r=0;
    for (int i=0;i<=m;++i) {
        if (!check.insert(t,relabel[first.conjugator][sf[r]])) return;
        if (i<m) r=tr[r][(first.calls>>i)&1];
    }
    assert(r==first.end);
    if (!check.paired(t)) return;
    ++passed[m+n];
    int row=relative[first.conjugator][second];
    cout<<put(names[first.end],"1325476")<<" "<<letters(first.calls,m)<<" "
        <<letters(y,n)<<" "<<names[row]<<"\n";
}
void finish(int n,int end,Key calls) {
    ++enumerated[n];
    const auto &p=place[end];
    const auto &t=types[p.type];
    if (t.odds>slack+2 || t.fixed>slack/2+2) return;
    auto hash_of=[&](int a) {
        Key hash=0;
        for (int i=0;i<=n;++i) hash^=t.weight[relabel[a][path[i]]];
        return hash;
    };
    if (2*n<=slack) {
        // This also records the current word as a possible first
        // connector when m=n. In that case both words must already
        // be in the dictionary, so the two passes are kept separate.
        for (int a:p.first)
            tables[n][p.type].words.emplace(hash_of(a),Word{end,a,calls});
    }
}
void lookup(int n,int end,Key calls) {
    const auto &p=place[end];
    const auto &t=types[p.type];
    if (t.odds>slack+2 || t.fixed>slack/2+2) return;
    int start=smallest[n&1][p.type];
    if (start>slack-n || start>n || start>slack/2) return;
    Key wanted=t.expected;
    int b=p.second;
    for (int i=0;i<=n;++i) wanted^=t.weight[relabel[b][path[i]]];
    // The two lengths have the same parity. Each query concerns
    // a different total length of the two connectors.
    for (int m=start;m<=min(n,slack-n);m+=2) {
        auto &words=tables[m][p.type].words;
        auto [it,last]=words.equal_range(wanted);
        for (;it!=last;++it) compare(t,m,it->second,n,b,calls);
    }
}
template<bool store>
void visit(int len,int r,Key calls) {
    int s=sf[r];
    if (used[s]) return;
    path[len]=s;
    if(len>=2 && ((calls^(calls>>(len-1)))&1)) {
        if constexpr(store) finish(len,r,calls);
        else lookup(len,r,calls);
    }
    if(len<(store?slack/2:slack-2)) {
        used[s]=true;
        visit<store>(len+1,tr[r][0],calls);
        visit<store>(len+1,tr[r][1],calls|(Key(1)<<len));
        used[s]=false;
    }
}
} // namespace

int main(int argc,char **argv) {
    assert(argc==2);
    limit=stoi(argv[1]);
    slack=840-2*limit;
    assert(4<=slack && slack<=K);
    init();
    visit<true>(0,0,0);
    assert(types.size()<=16);
    for (int i=0;i<2;++i) for (int j=0;j<int(types.size());++j) {
        int m=2+i;
        while (m<=slack/2 && tables[m][j].words.empty()) m+=2;
        smallest[i][j]=m;
    }
    visit<false>(0,0,0);
    for (int i=4;i<=slack;i+=2)
        cerr<<420-i/2<<" "<<enumerated[i/2]<<" "<<pairs_seen[i]<<" "<<passed[i]<<"\n";
}
