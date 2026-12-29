// Differences of the joint parities of two full Erin covers, up to
// relabelling and reversal. See parity-radius.md.
#ifdef NDEBUG
#error "Use assertions"
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>

using namespace std;
namespace {
using Word = uint64_t;
constexpr int N = 35, G = 5040;
constexpr Word bit(int s) { return Word(1) << (N - 1 - s); }
struct Action {
    int site[N], q[840];
};
Action act[G];
// Each row applies the 5,040 actions to a seven-bit piece of a support.
alignas(64) Word lookup[5][128][G];
void group() {
    string joint[840];
    map<string, int> index;
    for (int j = 0; j < 840; ++j) {
        cin >> joint[j];
        assert(cin && joint[j].size() == 4 && index.emplace(joint[j], j).second);
    }
    string v = "1234567";
    int i = 0;
    do {
        auto &g = act[i];
        bool odd = false;
        for (int a = 0; a < 7; ++a)
            for (int b = 0; b < a; ++b)
                odd ^= v[a] < v[b];
        fill(begin(g.site), end(g.site), -1);
        for (int j = 0; j < 840; ++j) {
            string s = joint[j];
            if (odd) {
                swap(s[0], s[1]);
                swap(s[2], s[3]);
            }
            for (char &c : s)
                c = v[c - '1'];
            int t = index.at(s);
            g.q[j] = t;
            int &k = g.site[j / 24];
            assert(k == -1 || k == t / 24);
            k = t / 24;
        }
        for (int j = 0; j < 5; ++j)
            for (int x = 1; x < 128; ++x) {
                int a = 34 - 7 * j - countr_zero(unsigned(x));
                lookup[j][x][i] = lookup[j][x & (x - 1)][i] | bit(g.site[a]);
            }
        ++i;
    } while (next_permutation(v.begin(), v.end()));
    assert(i == G);
}
vector<int> stab;
bool canonical(Word s) {
    auto a = lookup[0][s & 127], b = lookup[1][(s >> 7) & 127], c = lookup[2][(s >> 14) & 127],
         d = lookup[3][(s >> 21) & 127], e = lookup[4][s >> 28];
    stab.clear();
    for (int j = 0; j < G; ++j) {
        Word y = e[j] | d[j] | c[j] | b[j] | a[j];
        if (y > s)
            return false;
        if (y == s)
            stab.push_back(j);
    }
    assert(!stab.empty() && G % stab.size() == 0);
    return true;
}

int face[N][4], gen[24], need[N], radius, low, high;
Word border[N];
struct Entry {
    unsigned x, h;
    int cost;
};
unordered_map<unsigned, vector<Entry>> book[16];
unsigned mask[16];
int minimum[16];
void init() {
    for (int i = 0; i < N; ++i) {
        for (int &f : face[i]) {
            cin >> f;
            assert(0 <= f && f < N);
            border[i] |= bit(f);
        }
        assert(popcount(border[i]) == 4);
    }
    for (int &g : gen)
        for (int i = 0; i < 4; ++i) {
            int v;
            cin >> v;
            assert(0 <= v && v < 64);
            g |= v << (6 * i);
        }
    vector<Entry> options;
    for (int i = 0; i < 1024; ++i) {
        unsigned x;
        cin >> x;
        assert(cin && x < (1u << 24));
        if (!x)
            continue;
        unsigned h = 0;
        for (unsigned y = x; y; y &= y - 1)
            h ^= gen[countr_zero(y)];
        options.push_back({x, h, popcount(x)});
    }
    int count;
    cin >> count;
    assert(cin && count == 0 && options.size() == 1023);
    sort(options.begin(), options.end(),
         [](auto a, auto b) { return tie(a.cost, a.x) < tie(b.cost, b.x); });
    for (int m = 0; m < 16; ++m) {
        for (int j = 0; j < 4; ++j)
            if (m >> j & 1)
                mask[m] |= 63 << (6 * j);
        for (auto v : options)
            book[m][v.h & mask[m]].push_back(v);
        minimum[m] = book[m].at(0)[0].cost;
        assert((minimum[m] == array<int, 5>{4, 6, 8, 16, 16}[popcount(unsigned(m))]));
    }
    group();
}

int chosen[N], order[N], base[N], masks[N], length;
unsigned value[N];
Word all[81], types[81], candidates[N], supported[N], examined[N], calls;
Word totals[81];
void output(int w) {
    int equal = 0;
    totals[w] += G / stab.size();
    for (int j : stab) {
        auto &g = act[j];
        unsigned out[N]{};
        for (int a = 0; a < length; ++a) {
            int s = chosen[a];
            for (unsigned x = value[s]; x; x &= x - 1) {
                int t = g.q[24 * s + countr_zero(x)];
                out[t / 24] |= 1u << (t % 24);
            }
        }
        bool same = true;
        for (int a = 0; a < length; ++a) {
            int s = chosen[a];
            if (out[s] > value[s])
                return;
            if (out[s] < value[s]) {
                same = false;
                break;
            }
        }
        equal += same;
    }
    assert(equal && G % equal == 0);
    int size = G / equal;
    all[w] += size;
    ++types[w];
    cout << "orbit " << w << ' ' << size;
    for (int a = 0; a < length; ++a)
        cout << ' ' << chosen[a] << ' ' << value[chosen[a]];
    cout << '\n';
}
inline void put(int i, unsigned h) {
    for (int f : face[i]) {
        need[f] ^= h & 63;
        h >>= 6;
    }
}
void assign_site(int a, int left) {
    ++calls;
    if (a == length) {
        for (int v : need)
            assert(v == 0);
        output(radius - left);
        return;
    }
    int i = order[a], m = masks[a];
    left += base[i];
    unsigned h = 0;
    for (int k = 0; k < 4; ++k)
        h |= need[face[i][k]] << (k * 6);
    auto it = book[m].find(h & mask[m]);
    if (it == book[m].end())
        return;
    for (const auto &v : it->second) {
        if (v.cost > left)
            break;
        put(i, v.h);
        value[i] = v.x;
        assign_site(a + 1, left - v.cost);
        put(i, v.h);
    }
    value[i] = 0;
}
int flags(int i, Word s) {
    int m = 0;
    for (int j = 0; j < 4; ++j)
        if (s & bit(face[i][j]))
            m |= 1 << j;
    return m;
}
void assign_order(int k, Word single) {
    int cost = 0, deg[N]{}, sole[N]{};
    for (int a = 0; a < k; ++a) {
        int i = order[a] = chosen[a];
        int m = flags(i, single);
        sole[i] = popcount(unsigned(m));
        cost += base[i] = minimum[m];
        if (cost > radius)
            return;
        for (int f : face[i])
            ++deg[f];
    }
    ++supported[k];
    for (int a = 0; a < k; ++a) {
        int best = 0, rating = -1;
        for (int b = a; b < k; ++b) {
            int j = order[b];
            int score = 10 * popcount(single & border[j]) + sole[j];
            if (score > rating)
                best = b, rating = score;
        }
        swap(order[a], order[best]);
        int i = order[a];
        masks[a] = flags(i, single);
        for (int f : face[i])
            if (--deg[f] == 1)
                single |= bit(f);
    }
    length = k;
    assign_site(0, radius - cost);
}
// Encode the earliest four-set with the most significant bit. Every
// initial segment of a largest support in its orbit is largest too.
void choose(int k, int first, Word s, Word seen, Word repeated) {
    for (int i = first; i < N; ++i) {
        int n = k + 1;
        Word t = s | bit(i), cover = seen | border[i], multi = repeated | (seen & border[i]);
        int u = popcount(cover & ~multi);
        int remain = high - n;
        if (4 * n + 2 * ((u / 4) * 2 + min(u % 4, 2)) > radius)
            continue;
        if (4 * n + 2 * max(0, u - 4 * remain) > radius)
            continue;
        ++examined[n];
        if (!canonical(t))
            continue;
        ++candidates[n];
        chosen[k] = i;
        if (n >= low && 4 * n + 2 * u <= radius)
            assign_order(n, cover & ~multi);
        if (n < high)
            choose(n, i + 1, t, cover, multi);
    }
}
} // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 2 || argc == 4);
    radius = stoi(argv[1]);
    assert(radius >= 4 && radius <= 80);
    low = argc > 2 ? stoi(argv[2]) : 1;
    high = argc > 2 ? stoi(argv[3]) : radius / 4;
    assert(1 <= low && low <= high && high <= radius / 4);
    init();
    choose(0, 0, 0, 0, 0);
    for (int i = 1; i <= high; ++i)
        cout << "supports " << i << " " << examined[i] << " " << candidates[i] << " "
             << supported[i] << "\n";
    for (int w = 0; w <= radius; ++w) {
        assert(all[w] == totals[w]);
        if (types[w])
            cout << "weight " << w << ' ' << all[w] << ' ' << types[w] << '\n';
    }
    cout << "complete " << radius << ' ' << low << ' ' << high << ' ' << calls << endl;
}
