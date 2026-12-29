// Common strings of calls, aligned by position in the two round 5,002s.
// Read the binary output of opening_calls.cpp built with ERIN_EMIT_WORDS.
// A run of at least 320 letters contains an aligned 256-letter window.
// Windows contain 4 x 64 letters, stored least significant bit first.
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
#include <map>
#include <tuple>
#include <vector>
namespace {
using namespace std;
using U = uint64_t;
using Word = array<U, 14>;
using Key = array<U, 4>;
constexpr int count_words = 2670882, n = 834;
vector<Word> words, reversed;
vector<int> cost;

struct Best {
    int length = 0, start = 0, first = -1, second = -1, maxBobs = 0, distance = 0;
    long long ways = 0;
    void add(int lo, int length_, int i, int j) {
        if (length_ < length)
            return;
        int b = max(cost[i], cost[j]), d = 0;
        for (int k = 0; k < 14; k++)
            d += popcount(words[i][k] ^ reversed[j][k]);
        if (length_ > length) {
            length = length_;
            ways = 0;
        }
        if (!ways || tie(b, d, lo, i, j) < tie(maxBobs, distance, start, first, second)) {
            start = lo;
            first = i;
            second = j;
            maxBobs = b;
            distance = d;
        }
        ways++;
    }
    void report(const char *group) const {
        if (length < 320)
            return;
        cout << group << " " << length << " " << ways << " " << start + 1 << " " << start + length
             << " " << cost[first] << " " << cost[second] << " " << distance << " " << first << " "
             << second << "\n";
    }
};
Best best, equalCost;
map<int, Best> byCost;

void prepare(const char *name) {
    ifstream f(name, ios::binary);
    assert(f);
    words.resize(count_words);
    f.read(reinterpret_cast<char *>(words.data()), sizeof(Word) * words.size());
    assert(f && f.peek() == EOF);
    cost.resize(count_words);
    reversed.resize(count_words);
    for (int i = 0; i < count_words; i++) {
        for (int j = 0; j < n; j++)
            if ((words[i][j / 64] >> (j % 64)) & 1) {
                reversed[i][(n - 1 - j) / 64] |= U(1) << ((n - 1 - j) % 64);
                ++cost[i];
            }
        assert(cost[i] % 3 == 0 && cost[i] >= 393 && cost[i] <= 474);
    }
}

using Indexed = pair<Key, int>;
vector<Indexed> windows(const vector<Word> &w, int offset) {
    vector<Indexed> a(count_words);
    for (int i = 0; i < count_words; i++) {
        copy_n(w[i].begin() + offset, 4, a[i].first.begin());
        a[i].second = i;
    }
    sort(a.begin(), a.end());
    return a;
}

void consider(int k, int i, int j) {
    auto &a = words[i], &b = reversed[j];
    if (k > 0 && a[k - 1] == b[k - 1])
        return; // already counted one block earlier
    int lo = k == 0 ? 0 : 64 * k - countl_zero(a[k - 1] ^ b[k - 1]);
    int t = k + 4;
    while (t < 14 && a[t] == b[t])
        ++t;
    int hi = t < 14 ? 64 * t + countr_zero(a[t] ^ b[t]) : n;
    assert(0 <= lo && lo <= 64 * k && hi >= (k + 4) * 64 && hi <= n);
    if (hi - lo < 320)
        return;
    best.add(lo, hi - lo, i, j);
    if (cost[i] == cost[j]) {
        equalCost.add(lo, hi - lo, i, j);
        byCost[cost[i]].add(lo, hi - lo, i, j);
    }
}

long long scan(int k) {
    auto p = windows(words, k);
    auto q = windows(reversed, k);
    long long total = 0;
    int a = 0, b = 0;
    while (a < count_words && b < count_words) {
        if (p[a].first < q[b].first) {
            a++;
            continue;
        }
        if (p[a].first > q[b].first) {
            b++;
            continue;
        }
        int e = a + 1, f = b + 1;
        while (e < count_words && p[e].first == p[a].first)
            e++;
        while (f < count_words && q[f].first == q[b].first)
            f++;
        total += static_cast<long long>(e - a) * (f - b);
        for (int x = a; x < e; x++)
            for (int y = b; y < f; y++)
                consider(k, p[x].second, q[y].second);
        a = e;
        b = f;
    }
    return total;
}
} // namespace

int main(int argc, char **argv) {
    assert(argc == 2);
    prepare(argv[1]);
    for (int k = 0; k <= 9; k++) {
        auto m = scan(k);
        cout << "window " << k << " " << m << endl;
    }
    best.report("longest");
    equalCost.report("equal");
    for (auto &[b, item] : byCost)
        item.report("at");
}
