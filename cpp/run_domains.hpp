#pragma once
// Check a prescribed distribution of plain departures over the 70 triples.
// See bob-runs.md. C++20, assertions required.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <memory>
#include <vector>

#ifdef NDEBUG
#error This verification needs assertions
#endif

namespace runs {
using Bits = std::uint64_t;
using Byte = unsigned char;
using Pattern = std::array<int,5>;
using Layout = std::array<int,70>;
using Row = std::array<Byte,10>;
constexpr int sizes[] = {1,12,42,44,9};
constexpr int offsets[] = {0,1,13,55,99};

struct Port { int vertex, slot; };

struct Geometry {
    int tri[70][3], name[42][5];
    Port other[42][10];
    int number[42][5][108];

    void read() {
        for (auto& t : tri) for (int& i : t) std::cin >> i;
        for (int i=0; i<42; ++i) {
            for (int& a : name[i]) std::cin >> a;
            for (auto& [v,d] : other[i]) std::cin >> v >> d;
            for (auto& order : number[i]) {
                for (int k=0; k<=4; ++k) {
                    Bits all=0;
                    for (int h=0; h<sizes[k]; ++h) {
                        int& x=order[offsets[k]+h];
                        std::cin >> x;
                        assert(x>=0 && x<sizes[k]);
                        all |= Bits(1)<<x;
                    }
                    assert(std::popcount(all)==sizes[k]);
                }
            }
        }
        assert(std::cin);
        int groups[70]{};
        for (int i=0; i<42; ++i) for (int s=0; s<10; ++s) {
            auto [v,d]=other[i][s];
            assert(v>=0 && v<42 && d>=0 && d<10 && v!=i && (d^s)%2==1);
            assert(other[v][d].vertex==i && other[v][d].slot==s);
            int t=name[i][s/2];
            assert(t>=0 && t<70 && t==name[v][d/2]);
            int j=0;
            while (j<3 && tri[t][j]!=i) ++j;
            assert(j<3 && tri[t][(j+(s%2 ? 1 : 2))%3]==v);
            ++groups[t];
        }
        for (int n : groups) assert(n==6);
    }
};

// Heights are read in five positions. The two letters in each position
// are the sets of outgoing and incoming plain arcs at that position.
struct Source {
    std::vector<Pattern> shape;
    std::vector<std::vector<Row>> entries;
    void read() {
        int n;
        std::cin >> n;
        assert(n>0);
        shape.resize(n);
        entries.resize(n);
        for (int j=0; j<n; ++j) {
            for (int& a : shape[j]) {
                std::cin >> a;
                assert(a>=0 && a<=4);
            }
            int count;
            std::cin >> count;
            assert(count>0 && count<=65535);
            auto& data=entries[j];
            data.resize(count);
            for (auto& r : data) for (int s=0; s<10; ++s) {
                int a;
                std::cin >> a;
                assert(a>=0 && a<sizes[shape[j][s/2]]);
                r[s]=a;
            }
        }
        assert(std::cin);
    }
};

struct Relations {
    // link[s][a] has bit b if some row has letter a in slot s and
    // letter b in its companion slot.
    Bits link[10][44];
    void include(const Row& row) {
        for (int j=0; j<10; ++j)
            link[j][row[j]] |= Bits(1)<<row[j^1];
    }
};

struct List {
    Pattern heights;
    Relations full{};
    std::vector<Row> words;
    void make(const Geometry& g, int vertex, const Source& raw, int index) {
        heights=raw.shape[index];
        words=raw.entries[index];
        for (auto& r : words) {
            for (int s=0; s<10; ++s)
                r[s]=g.number[vertex][s/2][offsets[heights[s/2]]+r[s]];
            full.include(r);
        }
    }
};

struct Pending {
    Bits waiting=0, small=0;
    unsigned flags[42]{};
    void insert(int v, int position, int n) {
        waiting |= Bits(1)<<v;
        if (n<=400) small |= Bits(1)<<v;
        flags[v] |= 1u<<position;
    }
    int pop() {
        int v=std::countr_zero(small ? small : waiting);
        waiting &= ~(Bits(1)<<v);
        small &= ~(Bits(1)<<v);
        return v;
    }
};

class Solver {
    const Geometry& g;
    const List* active[42]{};
    std::vector<std::uint16_t> order[42];

    // The prefix of each list contains its currently viable rows. Children
    // only permute within the parent's prefix, so restoring its length is
    // sufficient at backtracking. The corresponding relations are immutable.
    struct State {
        int count[42];
        const Relations* relation[42];
    };
    std::vector<std::unique_ptr<Relations>> arena;
    size_t used=0;
    Relations& fresh() {
        if (arena.size()==used) arena.push_back(std::make_unique<Relations>());
        auto& r=*arena[used++];
        r=Relations{};
        return r;
    }
    void notify(Pending& q, const State& s, int v, int d) {
        auto [j,b]=g.other[v][d];
        if (s.count[j]>0) q.insert(j,b/2,s.count[j]);
    }
    bool filter(State& s, Pending& q) {
        while (q.waiting) {
            int v=q.pop();
            auto& list=order[v];
            const auto& words=active[v]->words;
            int n=s.count[v];
            unsigned work=q.flags[v];
            q.flags[v]=0;
            while (work) {
                int a=2*std::countr_zero(work);
                work &= work-1;
                auto [j,b]=g.other[v][a];
                auto [k,c]=g.other[v][a+1];
                const Bits* l=s.relation[j]->link[b];
                const Bits* r=s.relation[k]->link[c];
                // A surviving row needs the same third letter on the two
                // remaining sides of the triangle. A missing bit is final.
                int i=0;
                while (i<n) {
                    const Row& w=words[list[i]];
                    if (l[w[a]] & r[w[a+1]]) ++i;
                    else std::swap(list[i],list[--n]);
                }
                if (!n) return false;
            }
            if (n==s.count[v]) continue;
            s.count[v]=n;
            Relations& now=fresh();
            for (int i=0; i<n; ++i) now.include(words[list[i]]);
            const auto& old=*s.relation[v];
            for (int a=0; a<10; a+=2) {
                int len=sizes[active[v]->heights[a/2]];
                if (std::equal(now.link[a],now.link[a]+len,old.link[a])) continue;
                notify(q,s,v,a);
                notify(q,s,v,a+1);
            }
            s.relation[v]=&now;
        }
        return true;
    }
    bool visit(State s, Pending q, int depth) {
        ++nodes;
        if (!filter(s,q)) return false;
        int pick=-1;
        for (int i=0; i<42; ++i)
            if (s.count[i]>1 && (pick<0 || s.count[i]<s.count[pick])) pick=i;
        if (pick<0) return true;
        max_depth=std::max(max_depth,depth+1);
        auto& rows=order[pick];
        auto mark=used;
        for (int i=0; i<s.count[pick]; ++i) {
            std::swap(rows[0],rows[i]);
            State child=s;
            child.count[pick]=1;
            Relations& single=fresh();
            single.include(active[pick]->words[rows[0]]);
            child.relation[pick]=&single;
            Pending changed;
            for (int d=0; d<10; ++d) notify(changed,child,pick,d);
            if (visit(child,changed,depth+1)) return true;
            used=mark;
        }
        return false;
    }

public:
    Bits nodes=0;
    int max_depth=0;
    explicit Solver(const Geometry& graph) : g(graph) {}
    bool solve(const List* const input[42]) {
        used=nodes=0;
        max_depth=0;
        State s{};
        Pending q;
        for (int i=0; i<42; ++i) {
            const List& a=*(active[i]=input[i]);
            int n=s.count[i]=int(a.words.size());
            assert(n>0 && n<=65535);
            s.relation[i]=&a.full;
            if (int(order[i].size())<n) order[i].resize(n);
            for (int k=0; k<n; ++k) order[i][k]=k;
            for (int d=0; d<5; ++d) {
                auto [j,b]=g.other[i][2*d];
                assert(a.heights[d]==input[j]->heights[b/2]);
                if (a.heights[d]) q.insert(i,d,n);
            }
        }
        return visit(s,q,0);
    }
};
} // namespace runs
