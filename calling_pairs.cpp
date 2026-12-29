// Compare every unordered pair of different words in the known 5,002s.
// Input from opening_calls.cpp with ERIN_EMIT_WORDS. See calling_pairs.py.
// Equal raw words are compared to their own reverses separately.
#ifdef NDEBUG
#error "Keep assertions enabled"
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <vector>
#if defined(__AVX512VPOPCNTDQ__) && !defined(ERIN_SCALAR)
#include <immintrin.h>
#define VECTOR_COUNTS
#endif

namespace {
using namespace std;
using U = uint64_t;
using Word = array<U, 14>;
constexpr int n = 834;
static_assert(sizeof(Word) == 112);
struct Best {
    int d = n + 1;
    U count = 0;
    int i = -1, j = -1;
    void add(int x, int y, int z) {
        assert(z > 0 && z <= n);
        if (z < d) {
            d = z;
            i = x;
            j = y;
            count = 0;
        }
        if (z == d) {
            ++count;
            if (x < i || (x == i && y < j)) {
                i = x;
                j = y;
            }
        }
    }
    void print() const {
        assert(count && i >= 0 && j >= 0);
        cout << ' ' << d << ' ' << count << ' ' << i << ' ' << j;
    }
};

int distance(const Word &a, const Word &b) {
    int d = 0;
    for (int k = 0; k < 14; k++)
        d += popcount(a[k] ^ b[k]);
    return d;
}

U rev(U x) {
    x = (x >> 1 & 0x5555555555555555ull) | ((x & 0x5555555555555555ull) << 1);
    x = (x >> 2 & 0x3333333333333333ull) | ((x & 0x3333333333333333ull) << 2);
    x = (x >> 4 & 0x0f0f0f0f0f0f0f0full) | ((x & 0x0f0f0f0f0f0f0f0full) << 4);
    return __builtin_bswap64(x);
}

Word backwards(const Word &w) {
    Word z;
    U v = rev(w[13]);
    for (int j = 0; j < 13; j++) {
        U u = rev(w[12 - j]);
        z[j] = (u << 2) | (v >> 62);
        v = u;
    }
    z[13] = v >> 62;
    return z;
}

map<int, vector<Word>> bucket;
void read(const char *name) {
    ifstream f(name, ios::binary);
    assert(f);
    Word w, zero{};
    int cnt = 0;
    while (f.read(reinterpret_cast<char *>(&w), sizeof(w))) {
        assert((w[13] & ~3ull) == 0);
        int b = distance(w, zero);
        assert(b % 3 == 0 && b >= 393 && b <= 474);
        bucket[b].push_back(w);
        ++cnt;
    }
    assert(f.eof() && f.gcount() == 0 && cnt == 2670882 && bucket.size() == 28);
}

// Look at the middle of the calling first. Abort a comparison only when
// its sum of disagreements already exceeds the best complete distance.
constexpr int order[14] = {6, 4, 8, 2, 10, 5, 7, 3, 9, 1, 11, 0, 12, 13};
constexpr int step = 128;
#ifdef VECTOR_COUNTS
struct alignas(64) Pack {
    U w[14][8]{};
    template <int a, int b> inline __m512i compare(const Word &x) const {
        if constexpr (a + 1 == b) {
            auto a1 = _mm512_set1_epi64(x[order[a]]);
            auto a2 = _mm512_load_si512(w[order[a]]);
            return _mm512_popcnt_epi64(_mm512_xor_si512(a1, a2));
        } else {
            constexpr int mid = (a + b) / 2;
            return _mm512_add_epi64(compare<a, mid>(x), compare<mid, b>(x));
        }
    }
    inline void add(const Word &x, int i, int j, int end, bool same, Best &best) const {
        auto cutoff = _mm512_set1_epi64(best.d);
        auto val = compare<0, 4>(x);
        if (!_mm512_cmple_epi64_mask(val, cutoff))
            return;
        val = _mm512_add_epi64(val, compare<4, 8>(x));
        if (!_mm512_cmple_epi64_mask(val, cutoff))
            return;
        val = _mm512_add_epi64(val, compare<8, 14>(x));
        unsigned hits = _mm512_cmple_epi64_mask(val, cutoff);
        if (!hits)
            return;
        alignas(64) U v[8];
        _mm512_store_si512(v, val);
        for (; hits; hits &= hits - 1) {
            int k = countr_zero(hits);
            if (j + k < end && (!same || j + k > i))
                best.add(i, j + k, int(v[k]));
        }
    }
};
#endif

Best compare(const vector<Word> &a, const vector<Word> &b, bool reverse, int bound) {
    Best best;
    const bool same = (&a == &b);
    int m = min(int(a.size()), bound), n2 = min(int(b.size()), bound);
    U processed = 0;
    for (int origin = 0; origin < n2; origin += step) {
        int end = min(origin + step, n2);
#ifdef VECTOR_COUNTS
        Pack block[step / 8]{};
#else
        Word block[step];
#endif
        for (int j = origin; j < end; j++) {
            Word u = reverse ? backwards(b[j]) : b[j];
#ifdef VECTOR_COUNTS
            for (int k = 0; k < 14; k++)
                block[(j - origin) / 8].w[k][j % 8] = u[k];
#else
            block[j - origin] = u;
#endif
        }
        for (int i = 0; i < (same ? end - 1 : m); i++) {
            int start = same ? max(origin, i + 1) : origin;
            processed += end - start;
#ifdef VECTOR_COUNTS
            for (int j = start / 8 * 8; j < end; j += 8)
                block[(j - origin) / 8].add(a[i], i, j, end, same, best);
#else
            for (int j = start; j < end; j++)
                best.add(i, j, distance(a[i], block[j - origin]));
#endif
        }
    }
    assert(processed == (same ? U(m) * (m - 1) / 2 : U(m) * n2));
    assert(distance(a.at(best.i), reverse ? backwards(b.at(best.j)) : b.at(best.j)) == best.d);
    return best;
}

void solve(int a, int b, int bound) {
    const auto &x = bucket.at(a), &y = bucket.at(b);
    int m = min(int(x.size()), bound), p = min(int(y.size()), bound);
    auto f = compare(x, y, false, bound);
    auto r = compare(x, y, true, bound);
    cout << a << " " << b << " " << m << " " << p;
    f.print();
    r.print();
    if (a == b) {
        Best t;
        for (int i = 0; i < m; i++) {
            auto z = backwards(x[i]);
            assert(backwards(z) == x[i]);
            t.add(i, i, distance(x[i], z));
        }
        t.print();
    }
    cout << endl;
}
} // namespace

int main(int argc, char **argv) {
    // Read one binary file, then any number of lines giving a,b and a
    // sample bound (at least 2, or 2670882 for the full calculation).
    assert(argc == 2);
    read(argv[1]);
    for (int a, b, bound; cin >> a >> b >> bound;) {
        assert(a <= b && bound >= 2);
        solve(a, b, bound);
    }
    assert(cin.eof());
}
