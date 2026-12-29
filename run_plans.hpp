#pragma once
#include "run_domains.hpp"

// Enumerate height distributions on the 70 cyclic triples. A local
// pattern is just the five heights at the ordered pair, in its own order.
namespace runs {
class Plans {
    const Geometry& g;
    Bits has[42][5][5]{};
    const Source* src[42]{};

    bool propagate(Bits d[42], Bits q) const {
        while (q) {
            int i=std::countr_zero(q);
            q &= q-1;
            for (int u=0; u<5; ++u) {
                auto [j,b]=g.other[i][2*u];
                auto [k,c]=g.other[i][2*u+1];
                Bits x=0,y=0;
                for (int h=0; h<=4; ++h) if (d[i]&has[i][u][h]) {
                    x |= has[j][b/2][h];
                    y |= has[k][c/2][h];
                }
                if ((d[j]&x)!=d[j]) {
                    d[j]&=x;
                    if (!d[j]) return false;
                    q |= Bits(1)<<j;
                }
                if ((d[k]&y)!=d[k]) {
                    d[k]&=y;
                    if (!d[k]) return false;
                    q |= Bits(1)<<k;
                }
            }
        }
        return true;
    }

    template<class Callback>
    void explore(std::array<Bits,42> d, Bits touched, Callback& emit) const {
        if (!propagate(d.data(),touched)) return;
        int which=-1, best=65;
        for (int i=0; i<42; ++i) {
            int n=std::popcount(d[i]);
            if (n>1 && n<best) which=i, best=n;
        }
        if (which<0) {
            Layout a;
            std::array<int,42> ids;
            for (int i=0; i<42; ++i) {
                int h=ids[i]=std::countr_zero(d[i]);
                const auto& p=src[i]->shape[h];
                for (int k=0; k<5; ++k) a[g.name[i][k]]=p[k];
            }
            emit(a,ids);
            return;
        }
        for (Bits m=d[which]; m; m&=m-1) {
            d[which]=m & -m;
            explore(d,Bits(1)<<which,emit);
        }
    }
public:
    std::array<Bits,42> all{};
    explicit Plans(const Geometry& graph) : g(graph) {}
    void setup(int i, const Source& options) {
        src[i]=&options;
        int n=int(options.shape.size());
        assert(n>0 && n<=64);
        for (int j=0; j<n; ++j) {
            all[i]|=Bits(1)<<j;
            for (int k=0; k<5; ++k) has[i][k][options.shape[j][k]]|=Bits(1)<<j;
        }
    }
    template<class Callback>
    void enumerate(const std::array<Bits,42>& choices, Callback emit) const {
        for (int i=0; i<42; ++i) {
            assert((choices[i]&all[i])==choices[i]);
            if (!choices[i]) return;
        }
        explore(choices,(Bits(1)<<42)-1,emit);
    }
};
} // namespace runs
