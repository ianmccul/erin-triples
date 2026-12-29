// Independent traversal for kind 6. Insert Q-sets one at a time,
// splicing open paths. All 1024 starts are supplied, with no symmetry cut.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>

namespace {
struct Path {
    int end, distance;
};
struct State {
    Path forward[60], backward[60];
};

Path step[2][60];
std::int64_t count[61][841]{};
int order[20];

void extend(int level, State& routes, int closed, int longest) {
    if (level == 20) {
        ++count[closed][longest];
        return;
    }
    const int first = 3 * order[level];
    const State saved = routes;
    for (int bob : {0, 1}) {
        int cycles = closed, maximum = longest;
        for (int i = first; i < first + 3; ++i) {
            const auto [j, d] = step[bob][i];
            const auto [a, left] = routes.backward[i];
            const auto [b, right] = routes.forward[j];
            if (a == j) {
                assert(b == i && left == right);
                ++cycles;
                maximum = std::max(maximum, left + d);
            } else {
                routes.forward[a] = {b, left + d + right};
                routes.backward[b] = {a, left + d + right};
            }
        }
        extend(level+1, routes, cycles, maximum);
        routes = saved;
    }
}
} // namespace

int main() {
    int n;
    std::cin >> n;
    assert(n == 1024);
    for (int m = 0; m < n; ++m) {
        int mask, copies;
        std::cin >> mask >> copies;
        assert(mask == m && copies == 1);
        for (auto& choice : step) {
            int total = 0;
            for (auto& p : choice) {
                int cost;
                std::cin >> p.end >> p.distance >> cost;
                assert(std::cin && 0 <= p.end && p.end < 60 && p.distance > 0);
                total += p.distance;
            }
            assert(total == 840);
        }
        State paths;
        for (int i = 0; i < 60; ++i)
            paths.forward[i] = paths.backward[i] = {i, 0};
        for (int j = 0; j < 20; ++j) order[j] = (m + 7*j) % 20;
        extend(0, paths, 0, 0);
    }
    std::int64_t total = 0;
    for (int n = 1; n <= 60; ++n)
        for (int longest = 1; longest <= 840; ++longest) {
            if (!count[n][longest]) continue;
            total += count[n][longest];
            std::cout << n << " " << longest << " " << count[n][longest] << "\n";
        }
    assert(total == (1LL << 30));
}
