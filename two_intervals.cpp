// Five-letter case of two_departures.py. See two-departures.md.
// Use C++20 with assertions enabled. The two searches are independent.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
#include <atomic>
#ifdef NDEBUG
#error Keep assertions enabled
#endif

namespace {
using namespace std;
using U = uint64_t;
constexpr int nrows = 2520, nsix = 840, norbits = 22;
struct Row {
    int next[2], prev[2], s, value, moved, q, end, first_d, first_a;
};
struct Six {
    int g, h, flips, orbit, t;
    U code;
    unsigned xedge;
};
Row row[nrows];
Six six[nsix];

struct Tile {
    int n, g[60], h[60], edge[60];
    vector<pair<unsigned, U>> patterns; // mask of g pairs, mask of Y starts

    void extend(U free, unsigned x, U y) {
        if (!free) {
            patterns.emplace_back(x, y);
            return;
        }
        int s = countr_zero(free);
        int r = g[s], q = h[s], t = h[h[h[h[s]]]];
        free ^= 1ULL << s;
        if ((free >> r) & 1) extend(free ^ (1ULL << r), x | (1u << edge[s]), y);
        if ((free >> q) & 1) extend(free ^ (1ULL << q), x, y | (1ULL << s));
        if ((free >> t) & 1) extend(free ^ (1ULL << t), x, y | (1ULL << t));
    }
    void read(int width) {
        n = width;
        for (int i = 0; i < n; i++)
            cin >> g[i] >> h[i];
        int m = 0;
        for (int i = 0; i < n; i++) {
            assert(g[g[i]] == i && g[i] != i && h[h[h[h[h[i]]]]] == i && h[i] != i);
            if (i < g[i]) edge[g[i]] = edge[i] = m++;
        }
        assert(m == n / 2);
        extend((1ULL << n) - 1, 0, 0);
        assert(patterns.size() == (n == 20 ? 50 : 12500));
    }
} small, large;

Tile &model(int i) { return i < 12 ? small : large; }

void read_graph() {
    for (Row &r : row) {
        cin >> r.next[0] >> r.next[1] >> r.prev[0] >> r.prev[1] >> r.s >> r.value >> r.moved >>
            r.q >> r.end >> r.first_d >> r.first_a;
    }
    for (Six &s : six)
        cin >> s.g >> s.h >> s.flips;
    small.read(20);
    large.read(60);
    for (Six &s : six)
        cin >> s.orbit >> s.t;
    assert(cin);
    for (Six &s : six) {
        Tile &p = model(s.orbit);
        assert(s.orbit == six[s.g].orbit && s.orbit == six[s.h].orbit);
        assert(p.g[s.t] == six[s.g].t && p.h[s.t] == six[s.h].t);
        s.xedge = 1u << p.edge[s.t];
    }
}

// Replace the entry for each mask by the minimum on its supersets.
void minima(uint8_t *table, int bits) {
    int count = 1 << bits;
    for (int stride = 1; stride < count; stride *= 2)
        for (int i = 0; i < count; i += 2 * stride) {
            auto p = table + i;
            for (int j = 0; j < stride; j++)
                p[j] = min(p[j], p[j + stride]);
        }
}

namespace xcheck {
struct Part {
    uint8_t *costs;
    unsigned chosen, excluded;
};
Part parts[norbits];
int limit, depth;
U nodes;

vector<uint8_t> costs(Tile &p) {
    int b = p.n / 2;
    // All g-edges form a matching, so every subset can be completed.
    vector<uint8_t> a(1 << b, b);
    for (auto [x, y] : p.patterns)
        a[x] = popcount(x);
    minima(a.data(), b);
    assert(a.front() == p.n / 10);
    return a;
}

void backward(int v, int len, int price) {
    const Row &r = row[v];
    const Six &s = six[r.s];
    Part &p = parts[s.orbit];
    if (s.xedge & (p.chosen | p.excluded)) return;
    unsigned old = p.chosen, now = old | s.xedge;
    price += p.costs[now] - p.costs[old];
    if (price > limit) return;
    ++len;
    ++nodes;
    depth = max(depth, len);
    // The first row of X must be r=g d, with d one of the 72 ends.
    // Its suffix is enough here, even without selecting a rotation.
    if (price == len && six[s.g].code) throw logic_error("Possible X interval survived");
    if (len == limit) return;
    p.chosen = now;
    backward(r.prev[0], len, price);
    backward(r.prev[1], len, price);
    p.chosen = old;
}

void run(int maximum) {
    limit = maximum;
    auto a = costs(small), b = costs(large);
    for (int i = 0; i < norbits; ++i)
        parts[i].costs = (i < 12 ? a : b).data();
    int count = 0;
    for (auto &r : row)
        if (r.end >= 0) six[r.s].code = 1;
    for (const auto &r : row)
        if (r.end >= 0 && r.first_a) {
            for (auto &p : parts)
                p.chosen = p.excluded = 0;
            for (int t : {r.s, six[r.s].h}) {
                auto &s = six[t];
                parts[s.orbit].excluded |= s.xedge;
            }
            int q = r.prev[1 - r.end];
            assert(row[q].s == r.q);
            backward(q, 0, 84);
            cout << "X " << ++count << " " << nodes << " " << depth << " "
                 << double(clock()) / CLOCKS_PER_SEC << endl;
        }
    assert(count == 36);
    cout << "Excluded X through " << limit << " at " << nodes << " nodes, depth " << depth << endl;
}
} // namespace xcheck

namespace ycheck {
constexpr int lg = 21, chunk = 55;
struct Entry {
    U key;
    int cost;
};
thread_local Entry cache[1 << lg];
int perm[60][60], amount[3500];
U has[60][chunk];
uint8_t short_cost[1 << 20];

// Bring the first Y-start in a 60-orbit to vertex zero using an
// isomorphism commuting with both g and h. Just 3,500 patterns remain.
void prepare() {
    fill(begin(short_cost), end(short_cost), 255);
    for (auto [x, y] : small.patterns)
        short_cost[y] = popcount(y);
    minima(short_cost, 20);
    vector<U> list;
    for (auto [x, y] : large.patterns)
        if (y & 1) list.push_back(y);
    assert(list.size() == 3500);
    sort(list.begin(), list.end(), [](U a, U b) { return popcount(a) < popcount(b); });
    for (size_t i = 0; i < list.size(); i++) {
        amount[i] = popcount(list[i]);
        for (U m = list[i]; m; m &= m - 1)
            has[countr_zero(m)][i / 64] |= 1ULL << (i % 64);
    }
    assert(amount[0] == 3);
    for (int i = 0; i < 60; i++) {
        int *p = perm[i];
        fill(p, p + 60, -1);
        vector<int> queue = {i};
        p[i] = 0;
        for (size_t k = 0; k < queue.size(); k++) {
            int j = queue[k];
            for (int *h : {large.g, large.h}) {
                int t = h[j];
                if (p[t] < 0) {
                    p[t] = h[p[j]];
                    queue.push_back(t);
                } else
                    assert(p[t] == h[p[j]]);
            }
        }
        assert(queue.size() == 60);
        auto a = to_array(perm[i]);
        sort(a.begin(), a.end());
        for (int j = 0; j < 60; j++)
            assert(a[j] == j);
    }
}

int price_of(U m) {
    if (has_single_bit(m)) return 3;
    int first = countr_zero(m);
    U key = 0;
    for (U q = m & (m - 1); q; q &= q - 1)
        key |= 1ULL << perm[first][countr_zero(q)];
    Entry &item = cache[(key * 11400714819323198485ULL) >> (64 - lg)];
    if (item.key == key) return item.cost;
    item.key = key;
    int n = 0;
    const U *candidates[60];
    for (U q = key; q; q &= q - 1)
        candidates[n++] = has[countr_zero(q)];
    for (int j = 0; j < chunk; j++) {
        U a = candidates[0][j];
        for (int k = 1; k < n && a; k++)
            a &= candidates[k][j];
        if (a) return item.cost = amount[j * 64 + countr_zero(a)];
    }
    return item.cost = 255;
}

U mix(U x) {
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}
U masks[nrows];

struct Keys {
    vector<U> table, walk;
    U mask, used;
    void init(int bits) {
        assert(bits >= 1 && bits < 35);
        table.resize(1ULL << bits);
        walk.resize(1ULL << bits);
        mask = table.size() - 1;
        used = 0;
    }
    // Keep every reverse path, including any with an identical key.
    void insert(U key, U path) {
        assert(key);
        U i = key & mask;
        while (table[i])
            i = (i + 1) & mask;
        walk[i] = path;
        ++used;
        assert(used < mask);
        table[i] = key;
    }
} keys;

struct Part {
    U chosen;
    int price;
};
thread_local Part parts[norbits];
int limit, cut;
thread_local U nodes;
U count;
thread_local bool used[nsix];
thread_local int forward_path[256], head;
atomic<int> collisions, found;
// Reconstruct each matching suffix of the walk. The forward prefix
// has already marked the two copies of q. Also reserve the two copies
// of d. Both pairs belong to X and are disjoint since |X| >= 84.
void agree(int rowid, int len, U path) {
    ++collisions;
    int end = path >> 52, v = end;
    bool cover[nsix];
    copy(used, used + nsix, cover);
    int d = row[v].s;
    if (cover[d] || cover[six[d].g]) return;
    cover[d] = cover[six[d].g] = true;
    for (int j = 0; j < cut; j++) {
        int b = (path >> j) & 1;
        v = row[v].prev[b];
        int s = row[v].s, t = six[s].h;
        if (cover[s] || cover[t]) return;
        cover[s] = cover[t] = true;
    }
    if (v != rowid) return;
    for (int j = 0; j < nsix; j++)
        if (cover[j] != cover[six[j].g]) return;
    ++found;
#pragma omp critical
    {
        cout << "candidate " << head << " " << end << " " << len + cut << " ";
        for (int j = 0; j < len; j++)
            cout << forward_path[j];
        for (int j = cut - 1; j >= 0; j--)
            cout << ((path >> j) & 1);
        cout << endl;
    }
}

template <bool reverse> void visit(int r, int len, int cost, U hash, U path = 0) {
    const auto &e = row[r];
    if constexpr (!reverse) {
        U k = hash ^ masks[r];
        for (U i = k & keys.mask; keys.table[i]; i = (i + 1) & keys.mask) {
            if (keys.table[i] == k) agree(r, len, keys.walk[i]);
        }
        if (len >= max(cut - 1, limit - cut)) return;
    }
    int lo = reverse && !len ? e.end : 0;
    int hi = reverse && !len ? e.end + 1 : 2;
    // Backwards the new six depends on the call. Forwards it is fixed.
    for (int b = lo; b < hi; b++) {
        int v = reverse ? e.prev[b] : r;
        int s = row[v].s, t = six[s].h, i = six[s].orbit;
        if (used[s] || used[t]) continue;
        Part &p = parts[i];
        U now = p.chosen | (1ULL << six[s].t);
        int price = i < 12 ? short_cost[now] : price_of(now);
        int next_cost = cost - p.price + price;
        if (next_cost > limit) continue;
        ++nodes;
        U q = hash ^ six[s].code;
        if constexpr (reverse) {
            if (len + 1 == cut) {
                keys.insert(q ^ masks[v], path | (U(b) << len));
                ++count;
                continue;
            }
        }
        Part old = p;
        p = {now, price};
        used[s] = used[t] = true;
        if constexpr (reverse) {
            visit<true>(v, len + 1, next_cost, q, path | (U(b) << len));
        } else {
            for (int j = 0; j < 2; j++) {
                int u = e.next[j];
                if (len + 1 < cut && row[u].end == j && q == U(row[u].moved))
                    throw logic_error("Possible short Y");
                forward_path[len] = j;
                visit<false>(u, len + 1, next_cost, q);
            }
        }
        used[s] = used[t] = false;
        p = old;
        if constexpr (!reverse) break;
    }
}

void run(int maximum, int split, int bits) {
    limit = maximum;
    cut = split;
    assert(0 < cut && cut <= 52 && cut <= limit && limit < 255);
    prepare();
    keys.init(bits);
    for (int i = 0; i < nsix; i++) {
        auto value = [](int s) {
            int g = six[s].g;
            return (mix(min(s, g) + 17) & ~3ULL) ^ (s < g ? six[s].flips : 0);
        };
        six[i].code = value(i) ^ value(six[i].h);
    }
    for (int i = 0; i < nrows; i++)
        masks[i] = mix(10000 + i);
    U total = 0;
    for (bool back : {true, false}) {
        int n = 0;
        total = 0;
#pragma omp parallel for if (!back) schedule(dynamic, 1)
        for (int i = 0; i < nrows; i++) {
            nodes = 0;
            head = i;
            Row &r = row[i];
            if (r.end < 0 || (back && !r.first_d)) continue;
            int s = back ? r.s : r.q, t = six[s].g;
            used[s] = used[t] = true;
            if (back)
                visit<true>(i, 0, 0, r.moved, U(i) << 52);
            else
                visit<false>(i, 0, 0, r.value);
            used[s] = used[t] = false;
#pragma omp critical
            {
                total += nodes;
                cout << (back ? "D " : "A ") << ++n << " " << total << " " << count << " "
                     << double(clock()) / CLOCKS_PER_SEC << " " << i << " " << collisions << " "
                     << found << endl;
            }
        }
        assert(n == (back ? 36 : 72));
    }
    cout << "Key matches " << collisions << " surviving " << found << endl;
    if (found > 0) throw logic_error("Y to check");
    cout << "Excluded Y through " << limit << " using " << count << " reverse paths and " << total
         << " nonempty prefixes" << endl;
}
} // namespace ycheck
} // namespace

int main(int argc, char **argv) {
    read_graph();
    if (argc == 3 && string(argv[1]) == "X")
        xcheck::run(stoi(argv[2]));
    else if (argc == 5 && string(argv[1]) == "Y")
        ycheck::run(stoi(argv[2]), stoi(argv[3]), stoi(argv[4]));
    else
        throw invalid_argument("X maximum | Y maximum split bits");
}
