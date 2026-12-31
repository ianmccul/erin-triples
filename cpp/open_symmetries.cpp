// Count paths by shape, starting point and bob total. C++20, assertions enabled.
// Input and interpretation in python/open_symmetries.py.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Mask = uint64_t;
constexpr Mask all = (Mask(1)<<60)-1;

struct Cut {
    int i, j, cost, q, uses = 0;
};

void one(int shape) {
    int price, n;
    cin >> price;
    assert(price >= 0 && price <= 780);
    array<array<int,60>,2> step;
    for (auto &side : step) {
        Mask got = 0;
        for (int &v : side) {
            cin >> v;
            assert(cin && v >= 0 && v < 60);
            got |= Mask(1)<<v;
        }
        assert(got == all);
    }
    // Each triple of consecutive indices belongs to the same Q-set.
    for (int i=0; i<60; ++i) {
        int q = i/3*3;
        assert(step[0][i] != step[1][i]);
        assert(find(step[0].begin()+q,step[0].begin()+q+3,step[1][i]) != step[0].begin()+q+3);
    }
    cin >> n;
    assert(n == 140);
    vector<Cut> cuts;
    for (int k=0; k<n; ++k) {
        int i,j,c;
        cin >> i >> j >> c;
        assert(cin && i>=0 && i<60 && j>=0 && j<60 && i!=j);
        assert(c == 1 || c == -2);
        cuts.push_back({i,j,c,-1});
    }
    // Only use triples when plain. Each possible join in a triple has
    // two descriptions, one from three plains and one from three bobs.
    for (int i=0; i<60; ++i)
        for (int j=i+1; j<(i/3+1)*3; ++j)
            cuts.push_back({i,j,1,i/3});
    assert(cuts.size()==200);
    int pairs=0;
    array<int64_t,30> hist{};
    for (unsigned mask=0; mask<(1u<<20); ++mask) {
        Mask left = all;
        auto remove_cycle = [&](int i) {
            while ((left>>i)&1) {
                left ^= Mask(1)<<i;
                i = step[(mask>>(i/3))&1][i];
            }
        };
        remove_cycle(0);
        assert(left);
        Mask second = left;
        remove_cycle(countr_zero(left));
        if (left) continue;
        ++pairs;
        const int bobs = price + 3*popcount(mask);
        for (Cut &v : cuts) {
            if (v.q >= 0 && (mask>>v.q & 1)) continue;
            if (((second>>v.i) ^ (second>>v.j)) & 1) {
                int d = bobs+v.cost-391;
                assert(d>=0 && d%3==0 && d/3<30);
                ++hist[d/3];
                ++v.uses;
            }
        }
    }
    cout << shape << ' ' << pairs;
    for (auto &v : cuts) cout << ' ' << v.uses;
    for (auto v : hist) cout << ' ' << v;
    cout << '\n';
}

int main() {
    int n;
    cin >> n;
    assert(cin && n==72);
    for (int k=0; k<n; ++k) one(k);
}
