// Connectivity between the round 5,002s in count_5002.cpp. No binary
// switching assumption is made about compositions outside this family.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>

namespace calling_graph {
constexpr int radix[] = {1,3,9,27,81,243,729,2187,6561,19683,59049};
constexpr int width = radix[10], size = 512*width;
constexpr unsigned char absent = 255;
// The level is (bobs - 393)/3. Each exchange raises it by two.
// Each Q-set pair is one of BP, PB, BB and contributes 0, 0, 1.
using Byte = unsigned char;
using Layers = std::array<std::vector<int>, 29>;
std::vector<Byte> cost;
Layers layer;

void begin() { cost.assign(size, absent); }

void add(int x, int bobs) {
    assert(bobs >= 393 && bobs <= 477 && bobs%3 == 0);
    assert(0 <= x && x < size && cost[x] == absent);
    cost[x] = (bobs-393)/3;
    layer[cost[x]].push_back(x);
}

template<class F>
void neighbours(int x, F use) {
    const int m = x/width;
    auto visit = [&](int y) { if (cost[y] != absent) use(y); };
    for (int i = 0; i < 9; ++i) visit(x + ((m^(1 << i))-m)*width);
    for (int i = 0; i < 10; ++i) {
        int w = radix[i], d = x/w%3;
        if (d < 2) visit(x + (2-d)*w);
        else {
            visit(x-w);
            visit(x-2*w);
        }
    }
}

void descent(int weeks, int printed) {
    // Only paths beginning at Weeks are counted. At most 9 exchanges
    // and 7 changes from BB can be made on such a downward path.
    using Count = std::uint64_t;
    std::vector<Count> ways(size);
    std::vector<Byte> reaches(size, 0);
    ways[weeks] = 1;
    int edges = 0, sinks = 0, descent_count = 0;
    for (int h = 28; h >= 0; --h)
        for (int x : layer[h]) {
            int out = 0;
            neighbours(x, [&](int y) {
                if (cost[y] < h) {
                    ++out;
                    assert(std::numeric_limits<Count>::max()-ways[y] >= ways[x]);
                    ways[y] += ways[x];
                }
            });
            edges += out;
            if (!out) ++sinks;
        }
    for (int h = 0; h <= 28; ++h)
        for (int x : layer[h]) {
            reaches[x] = (h == 0);
            neighbours(x, [&](int y) {
                if (cost[y] < h && reaches[y]) reaches[x] = 1;
            });
            descent_count += reaches[x];
        }
    Count paths = 0;
    int endpoints = 0, compatible = 0;
    for (int x : layer[0]) {
        bool subset = true;
        for (int i = 0; i < 10; ++i) {
            int q = 1+x/radix[i]%3, w = 1+weeks/radix[i]%3;
            if (q & ~w) subset = false;
        }
        if (subset) ++compatible;
        if (ways[x]) ++endpoints;
        paths += ways[x];
    }
    std::cout << "Edges " << edges << ", local minima " << sinks
              << ", reach 393 by savings " << descent_count << '\n';
    std::cout << "From Weeks by savings to " << endpoints << " minima in "
              << paths << " orders, to printed minimum in " << ways[printed] << '\n';
    assert(edges == 11632972 && sinks == 21327 && descent_count == 551477);
    assert(compatible == endpoints && endpoints == 20 && paths == 1763360349 && ways[printed] == 83742277);
}

// Find the smallest possible maximum level on a path to the printed
// minimum. The first discovery assigns the final value. Any smaller
// one would have been obtained from a neighbour processed earlier.
void barriers(int printed) {
    Layers buckets;
    std::vector<Byte> peak(size, absent);
    peak[printed] = 0;
    buckets[0].push_back(printed);
    std::array<int, 29> extra{};
    for (int h = 0; h <= 28; ++h)
        for (std::size_t i = 0; i < buckets[h].size(); ++i) {
            int x = buckets[h][i];
            assert(peak[x] == h && h >= cost[x]);
            extra[h-cost[x]]++;
            neighbours(x, [&](int y) {
                if (peak[y] != absent) return;
                peak[y] = std::max(h, int(cost[y]));
                buckets[peak[y]].push_back(y);
            });
        }
    std::vector<int> rest;
    for (auto &v : layer)
        for (int x : v) if (peak[x] == absent) rest.push_back(x);
    assert(rest.size() == 2 && cost[rest[0]] == 9 && cost[rest[1]] == 10);
    for (int x : rest) {
        int degree = 0;
        neighbours(x, [&](int y) {
            assert(y != x && (y == rest[0] || y == rest[1]));
            ++degree;
        });
        assert(degree == 1);
        std::cout << "Separate pair " << 393+3*cost[x] << " mask " << x/width << " choices ";
        for (int i = 0; i < 10; ++i) std::cout << 1+x/radix[i]%3;
        std::cout << '\n';
    }
    for (int h = 0; h <= 28; ++h)
        if (extra[h]) std::cout << "Extra " << h*3 << " in " << extra[h] << " cases\n";
    assert((extra == std::array<int, 29>{2646841, 22953, 1047, 39}));
}

void report(int weeks, int printed) {
    assert(cost.at(weeks) == 25 && cost.at(printed) == 0);
    descent(weeks, printed);
    barriers(printed);
}
} // namespace calling_graph
