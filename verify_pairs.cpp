// Independent count of all pairs attaining or improving the small distances.
// Uses no ordering by cost and scans the full square for reversed pairs.
// Input is the binary file of opening_calls.cpp with ERIN_EMIT_WORDS.
// ./verify file [part modulus] covers left indices equal to part (mod modulus).
#ifdef NDEBUG
#error Assertions required
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>

namespace {
using namespace std;
using U = uint64_t;
using Word = array<U, 14>;
using Sample = array<U, 4>;
constexpr int N = 2670882, width = 834, chunk = 512;
struct Item {
    int cost;
    int rank;
};
vector<Word> base;
vector<Item> id;
vector<Sample> inputs;

inline int score(const Sample &x, const Sample &y) {
    return popcount(x[0] ^ y[0]) + popcount(x[1] ^ y[1]) + popcount(x[2] ^ y[2]) +
           popcount(x[3] ^ y[3]);
}

inline int bit(const Word &w, int i) { return int((w[i / 64] >> (i % 64)) & 1); }
Sample project(const Word &w, bool reverse) {
    // Read 256 different letters in the order 0,37,74,... modulo 834.
    static_assert(gcd(37, width) == 1);
    Sample p{};
    for (int i = 0; i < 256; ++i) {
        int pos = (37 * i) % width;
        p[i / 64] |= U(bit(w, reverse ? width - 1 - pos : pos)) << (i % 64);
    }
    return p;
}

void report(int i, int j, bool reverse, int estimate) {
    int diff = 0, c = 0;
    for (int k = 0; k < width; ++k) {
        int x = bit(base.at(i), k);
        int y = bit(base.at(j), reverse ? width - 1 - k : k);
        diff += x != y;
        c += x;
        if (diff > (reverse ? 92 : 32))
            return;
    }
    assert(diff >= estimate && c == id[i].cost);
    cout << "near " << reverse << " " << diff << " " << id[i].cost << " " << id[i].rank << " "
         << id[j].cost << " " << id[j].rank << " " << i << " " << j << endl;
}

template <bool reverse> void count(int part, int modulus) {
    U tried = 0, passed = 0, expect = 0;
    constexpr int cutoff = reverse ? 92 : 32;
    for (int i = part; i < N; i += modulus)
        expect += reverse ? N : i;
    for (int start = 0; start < N; start += chunk) {
        Sample right[chunk];
        int end = min(start + chunk, N);
        for (int j = start; j < end; ++j)
            right[j - start] = project(base[j], reverse);
        int i = part;
        if (!reverse && i <= start)
            i += modulus * (1 + (start - i) / modulus);
        for (; i < N; i += modulus) {
            int stop = reverse ? end : min(i, end);
            tried += stop - start;
            const auto a = inputs[i / modulus];
            for (int j = start; j < stop; ++j) {
                int val = score(a, right[j - start]);
                if (val <= cutoff) {
                    ++passed;
                    report(i, j, reverse, val);
                }
            }
        }
    }
    assert(tried == expect);
    cout << "done " << part << " " << modulus << " " << reverse << " " << tried << " " << passed
         << endl;
}
} // namespace

int main(int argc, char **argv) {
    assert(argc == 2 || argc == 4);
    int part = argc == 4 ? stoi(argv[2]) : 0;
    int modulus = argc == 4 ? stoi(argv[3]) : 1;
    assert(0 <= part && part < modulus && modulus <= N);
    ifstream f(argv[1], ios::binary);
    assert(f);
    base.resize(N);
    id.resize(N);
    int c[835]{};
    for (int i = 0; i < N; ++i) {
        auto &w = base[i];
        f.read(reinterpret_cast<char *>(&w), sizeof(w));
        assert(f && w[13] < 4);
        int b = 0;
        for (auto x : w)
            b += popcount(x);
        assert(b >= 393 && b <= 474 && b % 3 == 0);
        id[i] = {b, c[b]++};
        if (i % modulus == part)
            inputs.push_back(project(w, false));
    }
    assert(f.peek() == EOF && c[393] == 40);
    count<true>(part, modulus);
    count<false>(part, modulus);
}
