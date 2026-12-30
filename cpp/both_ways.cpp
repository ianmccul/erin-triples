// Read 512 permutations of 834 calling positions from both_ways.py.
// Each gives two alternative maps. The first 60 calling positions are
// 20 triples of switches. The other 774 calling positions are fixed.
// Count every setting, without pruning by bob count or by Q-set pair.
#ifdef NDEBUG
#error Compile with assertions enabled
#endif
#include <array>
#include <cassert>
#include <iostream>

int main() {
    std::array<int,835> count{};
    for (int test=0; test<512; ++test) {
        int fixed;
        std::cin >> fixed;
        assert(0 <= fixed && fixed <= 774);
        int image[2][834]{}, next[2][60]{};
        for (int b=0; b<2; ++b) {
            bool seen[834]{};
            for (int i=0; i<834; ++i) {
                int &j = image[b][i];
                std::cin >> j;
                assert(std::cin && 0 <= j && j < 834 && !seen[j]);
                seen[j] = true;
                if (b) assert((i<60) == (j != image[0][i]));
            }
        }
        // Follow fixed stretches to the next switch. Check also that
        // no entirely fixed circuit is left out of these stretches.
        int covered = 0;
        for (int i=0; i<60; ++i) {
            int a = i/3*3, v = image[1][i];
            assert(v == image[0][a] || v == image[0][a+1] || v == image[0][a+2]);
            for (int b=0; b<2; ++b) {
                int j = i;
                do {
                    j = image[b][j];
                    if (!b) ++covered;
                } while (j >= 60);
                next[b][i] = j;
            }
        }
        assert(covered <= 834);
        if (covered < 834) continue;
        int dest[60], state[20]{};
        for (int i=0; i<60; ++i) dest[i] = next[0][i];
        int bobs = fixed;
        for (unsigned t=0; t<(1u<<20); ++t) {
            // Binary reflected Gray code. Each step toggles one triple.
            if (t) {
                int k = 0;
                for (unsigned s=t; !(s&1); s>>=1) ++k;
                state[k] ^= 1;
                bobs += state[k] ? 3 : -3;
                for (int i=3*k; i<3*k+3; ++i) dest[i] = next[state[k]][i];
            }
            int x = 0, n = 0;
            do { x = dest[x]; ++n; } while (x);
            if (n == 60) ++count[bobs];
        }
    }
    std::cin >> std::ws;
    assert(std::cin.eof());
    for (int b=0; b<=834; ++b)
        if (count[b]) std::cout << b << ' ' << count[b] << '\n';
}
