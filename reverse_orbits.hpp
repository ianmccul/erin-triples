#pragma once
// Orbits of ordered suffixes under reversal and relabelling.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

namespace {
using Key = uint64_t;
using Small = uint16_t;
constexpr int R=2520, S=840, K=42;
string names[R], suffix[S];
int sf[R], tr[R][4], inv[R];
Small relabel[R][S];
int relative[R][R];


string put(const string &g, string r) {
    for (char &c:r) c=g[c-'1'];
    return r;
}
string inverse(string s) {
    string g=s;
    for (int i=0;i<7;++i) g[s[i]-'1']='1'+i;
    return g;
}
string bar(string s) {
    swap(s[0],s[1]);
    swap(s[2],s[3]);
    return s;
}
struct Type {
    int orbit[S], pos[S], size[S], count=0, odds=0, fixed=0;
    Key weight[S], expected=0;
    explicit Type(const string &g, const map<string,int> &index) {
        fill_n(orbit,S,-1);
        Key z=1234567;
        for (int i=0;i<S;++i) if (orbit[i]<0) {
            // Keys index the table only. Every hit gets the exact test.
            z^=z<<13;z^=z>>7;z^=z<<17;
            int u=i,d=0;
            do {
                orbit[u]=count;
                pos[u]=d++;
                weight[u]=z;
                u=index.at(put(g,bar(suffix[u])));
            } while (u!=i);
            if (d==1) ++fixed;
            if (d%2) { expected^=z; ++odds; }
            assert(d<=12);
            size[count++]=d;
        }
    }
};
vector<Type> types;
struct Placement {
    int type=-1;
    vector<Small> first;
    int second=-1;
};
Placement place[R];
struct Word {
    int end, conjugator;
    uint64_t calls;
};
struct Dictionary {
    // A multimap, since different words can have identical parity vectors.
    unordered_multimap<Key,Word> words;
};
vector<Dictionary> tables[K+1];

using Path=array<int,K+1>;
Path path;
bool used[S]{};
uint64_t enumerated[K+1]{}, pairs_seen[K+1]{}, passed[K+1]{};
void init() {
    map<string,int> rows,sets;
    string id="1234567",r=id;
    do {
        int p=0;
        for (int i=0;i<7;++i) for(int j=i+1;j<7;++j) p+=r[j]<r[i];
        if (p%2==0) {
            int n=rows.size();
            rows[r]=n;
            names[n]=r;
            string s=r.substr(3);
            auto a=sets.emplace(s,int(sets.size())).first;
            suffix[sf[n]=a->second]=s;
        }
    } while (next_permutation(r.begin(),r.end()));
    assert(rows.size()==R && sets.size()==S && names[0]==id);
    for (int i=0;i<R;++i) {
        tr[i][0]=rows.at(put(names[i],"3152746"));
        tr[i][1]=rows.at(put(names[i],"3152467"));
        tr[i][2]=rows.at(put(names[i],"2351746"));
        tr[i][3]=rows.at(put(names[i],"2351467"));
        inv[i]=rows.at(inverse(names[i]));
        for (int j=0;j<S;++j) relabel[i][j]=sets.at(put(names[i],suffix[j]));
        for (int j=0;j<R;++j)
            relative[i][j]=rows.at(put(inverse(names[i]),names[j]));
    }
    const string flip="1325476";
    for (int i=0;i<R;++i) if(place[i].type<0) {
        int index=types.size();
        string g=put(names[i],flip);
        types.emplace_back(g,sets);
        // If a connector has end row e relative to its start, its
        // reversing map is e*flip. Conjugate that map to g (first
        // connector) or inverse(g) (second connector).
        for (int j=0;j<R;++j) {
            auto end=[&](const string &y) {
                return rows.at(put(inverse(names[j]),put(y,put(names[j],flip))));
            };
            auto &z=place[end(g)];
            assert(z.type==-1 || z.type==index);
            z.type=index;
            z.first.push_back(j);
            auto &w=place[end(inverse(g))];
            if (w.second<0) w.second=j;
        }
    }
    for (auto &p:place) assert(!p.first.empty() && p.second>=0);
    for (auto &d:tables) d.resize(types.size());
}

struct Exact {
    int mask[S]{};
    bool insert(const Type &t,int s) {
        int &x=mask[t.orbit[s]];
        int b=1<<t.pos[s];
        if (x&b) return false;
        x|=b;
        return true;
    }
    bool paired(const Type &t) const {
        for (int j=0;j<t.count;++j) {
            int x=mask[j];
            if (!x) {
                if (t.size[j]%2) return false;
                continue;
            }
            int a=countr_zero(unsigned(x)), p=a;
            while ((x&=x-1)) {
                int k=countr_zero(unsigned(x));
                if ((k-p)%2==0) return false;
                p=k;
            }
            if ((a+t.size[j]-p)%2==0) return false;
        }
        return true;
    }
};

string letters(Key w,int n) {
    string s;
    for (int i=0;i<n;++i) s+="PB"[(w>>i)&1];
    return s;
}
} // namespace
