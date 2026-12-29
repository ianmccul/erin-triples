// The rows of the two blocks in the known two-block census.
// Compile as C++20 with assertions. Input from row_partitions.py.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <utility>
#include <vector>

namespace {
using namespace std;
using U = uint64_t;
using Key = array<U,14>;  // the 840 ordered suffixes in lexicographic order
using Sig = array<array<int,4>,7>;
struct Action {
    array<int,7> inverse;
    array<int,840> index;
};
vector<string> suffixes;
vector<Action> actions;
void setup() {
    map<string,int> index;
    string g="1234567";
    do {
        string s=g.substr(0,4);
        if (!index.contains(s)) {
            index.emplace(s,int(suffixes.size()));
            suffixes.push_back(s);
        }
    } while (next_permutation(g.begin(),g.end()));
    assert(suffixes.size()==840);
    do {
        Action a;
        int parity=0;
        for (int i=0;i<7;i++) {
            a.inverse[g[i]-'1']=i;
            for (int j=0;j<i;j++) parity^=(g[i]<g[j]);
        }
        for (int i=0;i<840;i++) {
            auto s=suffixes[i];
            if (parity) {
                swap(s[0],s[1]);
                swap(s[2],s[3]);
            }
            for (char &x:s) x=g[x-'1'];
            a.index[i]=index.at(s);
        }
        actions.push_back(a);
    } while (next_permutation(g.begin(),g.end()));
    assert(actions.size()==5040);
}

struct Canonical {
    Key key{};
    int preserving=0, total=0, which=-1;
    void test(const vector<int> &side, int choice) {
        // For a given bell count its co-occurrences with each other bell,
        // in each ordered pair of places 45 or 67. These are unchanged
        // by reversal. Sorting puts a necessary condition on the image.
        array<Sig,7> sig{};
        for (int s:side) {
            const string &r=suffixes[s];
            for (int i=0;i<4;i++)
                for (int j=0;j<4;j++) if (i!=j)
                    sig[r[i]-'1'][r[j]-'1'][2*(i/2)+j/2]++;
        }
        for (auto &v:sig) sort(v.begin(),v.end());
        auto sorted=sig;
        sort(sorted.begin(),sorted.end());
        for (const auto &a:actions) {
            bool ok=true;
            for (int i=0;i<7;i++) if (sig[a.inverse[i]]!=sorted[i]) {
                ok=false;
                break;
            }
            if (!ok) continue;
            Key candidate{};
            for (int s:side) {
                int j=a.index[s];
                candidate[j/64]|=U(1)<<(j%64);
            }
            if (which<0 || candidate<key) {
                key=candidate;
                which=choice;
                total=preserving=0;
            }
            if (candidate==key) {
                total++;
                preserving+=(choice==which);
            }
        }
    }
};

#ifdef ENUMERATE_JOINS
#include "join_limits.hpp"
#endif

struct Result {
    int size=0, preserve=0, total=0, mask=0, calls=0;
    U slots=0;
    long long copies=0, orbit_weight=0;
#ifdef ENUMERATE_JOINS
    JoinCount joins;
#endif
};

struct Local {
    int size=0, count=0, weight=0, calls=0;
#ifdef ENUMERATE_JOINS
    JoinCount joins;
#endif
};
map<Key,Result> census;
void process(int m,int multiplicity) {
    int slot[840], step[2][60], length[60]{};
    for (int &i:slot) {
        cin>>i;
        assert(cin && 0<=i && i<60);
        length[i]++;
    }
    for (auto &perm:step) {
        array<int,60> seen{};
        for (int &j:perm) {
            cin>>j;
            assert(cin && 0<=j && j<60 && !seen[j]++);
        }
    }
    int n;
    cin>>n;
    assert(cin && n*multiplicity==20);
    vector<vector<int>> stabilizer(n);
    for (auto &a:stabilizer) {
        int d;
        cin>>d;
        assert(cin && 0<=d && d<=20);
        a.resize(d);
        int seen=0;
        for (int &mask:a) {
            cin>>mask;
            assert(cin && !(seen & mask) && mask>0 && mask<(1<<20));
            seen|=mask;
        }
        assert(seen==(1<<20)-1);
    }
#ifdef ENUMERATE_JOINS
    join_tables.read(multiplicity);
#endif
    // A slot contains the Q-source at its end and all the forced starts
    // leading to that source. Whole slots must belong to one circuit.
    map<U,Local> table;
    for (int calls=0;calls<(1<<20);calls++) {
        U left=(U(1)<<60)-1;
        int first=0;
        int j=0;
        do {
            first+=length[j];
            left^=U(1)<<j;
            j=step[(calls>>(j/3))&1][j];
        } while (j!=0);
        assert(left);
        U second=left;
        int start=countr_zero(left);
        j=start;
        do {
            left^=U(1)<<j;
            j=step[(calls>>(j/3))&1][j];
        } while (j!=start);
        if (left) continue;
        int fixes=0;
        for (const auto &a:stabilizer) {
            bool keep=true;
            for (int cycle:a) if ((cycle & calls)!=0 && (cycle & calls)!=cycle) {
                keep=false;
                break;
            }
            fixes+=keep;
        }
        assert(fixes>0);
        auto &item=table[second];
        item.count++;
        item.weight+=fixes;
        item.calls=calls;
        item.size=min(first,840-first);
#ifdef ENUMERATE_JOINS
        join_tables.scan(calls,fixes,first,item.joins);
#endif
    }
    for (auto [second,item]:table) {
        vector<int> v[2];
        for (int j=0;j<840;j++) v[(second>>slot[j])&1].push_back(j);
        if (v[0].size()>v[1].size()) swap(v[0],v[1]);
        assert(int(v[0].size())==item.size);
        Canonical a;
        a.test(v[0],0);
        if (item.size==420) a.test(v[1],1);
        assert(a.preserving>0 && (a.total==a.preserving || a.total==2*a.preserving));
        auto &z=census[a.key];
        if (!z.size) {
            z.size=item.size;
            z.preserve=a.preserving;
            z.total=a.total;
            z.mask=m;
            z.calls=item.calls;
            z.slots=second;
        }
        assert(z.size==item.size && z.preserve==a.preserving && z.total==a.total);
        z.copies+=item.count*multiplicity;
        z.orbit_weight+=item.weight*multiplicity;
#ifdef ENUMERATE_JOINS
        z.joins.add(item.joins,multiplicity);
#endif
    }
}
} // namespace

int main() {
    using namespace std;
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    setup();
    int m,weight,k=0;
    while (cin>>m>>weight) {
        process(m,weight);
        ++k;
    }
    assert(k==72 && cin.eof());
    for (const auto &[key,z]:census) {
        assert(z.copies*z.total%20==0 && z.orbit_weight%20==0);
        cout<<z.size<<' '<<z.preserve<<' '<<z.total<<' '
            <<z.copies*z.total/20<<' '<<z.orbit_weight/20<<' '
            <<z.mask<<' '<<z.calls<<' '<<z.slots;
#ifdef ENUMERATE_JOINS
        z.joins.output(z.total);
#endif
        cout<<'\n';
    }
#ifdef ENUMERATE_JOINS
    join_tables.report();
#endif
}
