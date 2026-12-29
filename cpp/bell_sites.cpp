// Integer search in groups of four crossing corners. See bell-sites.md.
// Run via bell_sites.py. Shared table and singleton operations are in
// parity_domains.hpp. Assertions are required.
#include "parity_domains.hpp"
#include <map>
#include <numeric>
#include <tuple>
#include <utility>
using namespace std;
namespace {
namespace flow {

// grid converts 30 x 24 slots to the 480 positions, un indexes the crossings.
int grid[30][24], un[80][3], P[480], Z[40];
int eq0[30][4], eq[30];

long long tick, fields, pres, hits;
// Encode an exact margin at each of the eight corners by a decimal
// digit. Only a small fraction of the possible eight-digit codes occur.
// Map the occupied codes to consecutive indices by rank in a bit set.
struct SlotRef {
    Mask mask;
    const Domain *domain;
};
struct Bucket {
    Word known;
    unsigned before;
};
Bucket readcount[100000000 / 64];
vector<SlotRef> lookup;
int offset[30], partner[30], labels[30][4];
constexpr int skips[4] = {0, 4, 7, 9};
int packed(int c, const int *z) {
    auto &w = labels[c];
    return int(z[w[0]]) + 10 * (int(z[w[1]]) + 10 * (int(z[w[2]]) + 10 * int(z[w[3]])));
}
int rankof(const Bucket &bag, int i) {
    return bag.before + popcount(bag.known & ((Word(1) << (i % 64)) - 1));
}
// At a corner with fixed crossing count y use digit skips[y]+x,
// where x is one of the other counts. This gives the constant part
// of the code. The variable parts come from the two packed quartets.
int state_label(int c) {
    int a = 0;
    for (int i = 7; i >= 0; i--) {
        const auto &w = grid[c];
        int j = i * 3 + (i < 4 ? 1 : 2), k = i * 3 + (i < 4 ? 2 : 1);
        a = 10 * a + (P[w[j]] + skips[P[w[k]]]);
    }
    return a;
}
void makelookup() {
    for (int c = 0; c < 30; c++) {
        for (int i = 0; i < 4; i++)
            labels[c][i] = grid[c][3 * i + 1] / 12;
    }
    for (int c = 0; c < 30; c++) {
        partner[c] = -1;
        for (int d = 0; d < 30; d++) {
            bool ok = true;
            for (int i = 0; i < 4; i++)
                if (grid[c][3 * i + 14] / 12 != labels[d][i])
                    ok = false;
            if (ok) {
                assert(partner[c] < 0);
                partner[c] = d;
            }
        }
        assert(partner[c] >= 0);
    }
    vector<tuple<unsigned, int, int>> choices;
    for (int i = 0; i < (int)table.size(); i++) {
        auto &d = table[i];
        for (int j = 0; j < (int)d.encoding.size(); j++) {
            unsigned a = 0;
            auto count_at = [&](int k) {
                return int((d.parity >> k) & 1) + 2 * int(!(d.slot[k].small >> j & 1));
            };
            for (int u = 7; u >= 0; u--) {
                int x = count_at(u * 3 + (u < 4 ? 1 : 2)), y = count_at(u * 3 + (u < 4 ? 2 : 1));
                assert(x + y + count_at(3 * u) == 3);
                a = a * 10 + skips[y] + x;
            }
            assert(a < 100000000);
            readcount[a / 64].known |= Word(1) << (a % 64);
            choices.emplace_back(a, i, j);
        }
    }
    unsigned sum = 0;
    for (auto &m : readcount) {
        m.before = sum;
        sum += popcount(m.known);
    }
    lookup.resize(sum);
    for (auto [a, i, j] : choices) {
        auto &q = lookup[rankof(readcount[a / 64], a)];
        assert(!q.mask || q.domain == &table[i]);
        q.domain = &table[i];
        q.mask |= Mask(1) << j;
    }
}
int sweep[30];
void test(int j, int k) {
    fields++;
    int places[30];
    for (int h = 0; h < 30; h += 2) {
        int c = sweep[h], d = partner[c];
        int a = packed(c, Z), b = packed(d, Z);
        int u = offset[c] + a - 10000 * b, v = offset[d] + b - 10000 * a;
        if (!((readcount[u / 64].known >> (u % 64)) & 1) ||
            !((readcount[v / 64].known >> (v % 64)) & 1))
            return;
        places[c] = u;
        places[d] = v;
    }
    pres++;
    State s;
    for (int i = 0; i < 30; i++) {
        int u = places[i];
        auto &r = lookup[rankof(readcount[u / 64], u)];
        active[i] = r.domain;
        s[i] = r.mask;
        // All counts are fixed before the singleton propagation.
        s.sent[i] = (Mask(1) << 48) - 1;
    }
    if (!search<0, 30>(s, Queue{(Mask(1) << 30) - 1}))
        return;
    hits++;
    int n[480];
    for (int t = 0; t < 40; t++)
        for (int i = 0; i < 12; i++)
            n[12 * t + i] = P[12 * t + i] + (i >= 6 ? 0 : i % 2 ? -Z[t] : Z[t]);
    cout << "ok " << j << " " << k << " ";
    for (int c = 0; c < 30; c++)
        for (int i = 0; i < 24; i++)
            cout << n[grid[c][i]];
    for (int c = 0; c < 30; c++)
        cout << " " << active[c]->encoding[first(s[c])];
    cout << "\n";
}
// Each equation has four distinct variables, all with coefficient one.
// Solve z modulo 13. Every sum of four counts is in 0..12.
// A vector of residues. The 40 coordinates for z are followed by
// the five consistency tests on the right hand sides and zero padding.
struct alignas(64) V {
    uint8_t a[64];
    V add(const V &y) const {
        V out;
        for (int i = 0; i < 64; i++) {
            uint8_t z = a[i] + y.a[i];
            out.a[i] = min(z, uint8_t(z - 13));
        }
        return out;
    }
    V scale(int y) const {
        V out;
        for (int i = 0; i < 64; i++)
            out.a[i] = (a[i] * y) % 13;
        return out;
    }
    bool bad(const V &w) const {
        unsigned char h = 0;
        for (int i = 0; i < 64; i++)
            h |= uint8_t(a[i] > w.a[i]);
        return h;
    }
};
V rhs[30][13], col[15];
int freeid[15], inv[13];
// Row-reduce the coefficient matrix once, applying the same row
// operations to an identity matrix to handle variable right sides.
void initZ() {
    int a[30][70]{};
    for (int c = 0; c < 30; c++) {
        a[c][40 + c] = 1;
        for (int i : eq0[c])
            a[c][i] = 1;
    }
    for (int i = 1; i < 13; i++)
        for (int j = 1; j < 13; j++)
            if (i * j % 13 == 1)
                inv[i] = j;
    int piv[40];
    int r = 0, f = 0;
    for (int j = 0; j < 40; j++) {
        int k = r;
        while (k < 30 && !a[k][j])
            k++;
        if (k == 30) {
            piv[j] = -1;
            assert(f < 15);
            freeid[f++] = j;
            continue;
        }
        swap(a[k], a[r]);
        int z = inv[a[r][j]];
        for (int &y : a[r])
            y = y * z % 13;
        for (int l = 0; l < 30; l++)
            if (l != r) {
                int u = 13 - a[l][j];
                for (int p = 0; p < 70; p++)
                    a[l][p] = (a[l][p] + u * a[r][p]) % 13;
            }
        piv[j] = r++;
    }
    assert(r == 25 && f == 15);
    for (int i = 0; i < 15; i++) {
        for (int j = 0; j < 40; j++)
            if (piv[j] >= 0)
                col[i].a[j] = (13 - a[piv[j]][freeid[i]]) % 13;
        col[i].a[freeid[i]] = 1;
    }
    for (int i = 0; i < 30; i++)
        for (int k = 0; k < 13; k++) {
            for (int j = 0; j < 40; j++)
                if (piv[j] >= 0)
                    rhs[i][k].a[j] = a[piv[j]][40 + i] * k % 13;
            for (int j = 0; j < 5; j++)
                rhs[i][k].a[40 + j] = a[25 + j][40 + i] * k % 13;
        }
}
struct StateZ {
    int8_t lo[40], hi[40];
    int width[40];
    struct Step {
        V delta, maximum;
        int n;
    };
    Step layer[15];
    int N, id, tag;
    void visit(int d, const V &x) {
        tick++;
        if (d == N) {
            for (int j = 0; j < 40; j++)
                Z[j] = lo[j] + x.a[j];
            test(id, tag);
            return;
        }
        const Step &e = layer[d];
        V tmp = x;
        for (int k = 0; k <= e.n; k++) {
            if (!tmp.bad(e.maximum))
                visit(d + 1, tmp);
            if (k < e.n)
                tmp = tmp.add(e.delta);
        }
    }
    void solve(int a, int b) {
        V x{};
        id = a;
        tag = b;
        for (int j = 0; j < 40; j++) {
            width[j] = hi[j] - lo[j];
            x.a[j] = (13 - lo[j]) % 13;
        }
        for (int i = 0; i < 30; i++) {
            if (unsigned(eq[i]) > 12)
                return;
            x = x.add(rhs[i][eq[i]]);
        }
        for (int i = 40; i < 45; i++)
            if (x.a[i])
                return;
        V v[15];
        int f[15];
        bool chosen[40]{};
        int len = 15;
        for (int i = 0; i < 15; i++) {
            v[i] = col[i];
            f[i] = freeid[i];
            chosen[f[i]] = true;
            if (x.a[f[i]])
                x = x.add(v[i].scale(13 - x.a[f[i]]));
        }
        // Exchange the free variables to take narrow intervals first.
        for (int w = 0; w < 3; w++)
            for (int j = 0; j < 40; j++)
                if (width[j] == w && !chosen[j]) {
                    int pick = -1, best = w;
                    for (int i = 0; i < len; i++)
                        if (v[i].a[j] && width[f[i]] > best) {
                            pick = i;
                            best = width[f[i]];
                        }
                    if (pick < 0)
                        continue;
                    V y = v[pick].scale(inv[v[pick].a[j]]);
                    for (int i = 0; i < len; i++)
                        if (i != pick && v[i].a[j])
                            v[i] = v[i].add(y.scale(13 - v[i].a[j]));
                    if (x.a[j])
                        x = x.add(y.scale(13 - x.a[j]));
                    chosen[f[pick]] = false;
                    chosen[j] = true;
                    v[pick] = y;
                    f[pick] = j;
                }
        // Parameterise z minus the lower bounds. Once a coordinate
        // has no unassigned dependencies we can test its upper bound.
        // The scores below affect only the order of the free variables.
        unsigned dep[40]{}, active = 0;
        for (int i = 0; i < len; i++)
            if (width[f[i]]) {
                active |= 1u << i;
                for (int j = 0; j < 40; j++)
                    if (v[i].a[j])
                        dep[j] |= 1u << i;
            }
        for (int j = 0; j < 40; j++)
            if (!dep[j] && x.a[j] > width[j])
                return;
        N = 0;
        while (active) {
            int score[15]{};
            for (int j = 0; j < 40; j++)
                if (!chosen[j]) {
                    unsigned h = dep[j] & active;
                    int n = popcount(h);
                    int z = (4 - width[j]) * (n == 1   ? 144
                                              : n == 2 ? 36
                                              : n == 3 ? 12
                                              : n == 4 ? 4
                                              : n == 5 ? 2
                                                       : 1);
                    while (h) {
                        score[countr_zero(h)] += z;
                        h &= h - 1;
                    }
                }
            int p = -1, best = -10000;
            for (int j = 0; j < len; j++)
                if (active >> j & 1) {
                    int q = score[j] - 30 * width[f[j]];
                    if (q > best)
                        best = q, p = j;
                }
            active ^= 1u << p;
            Step &e = layer[N++];
            e.delta = v[p];
            e.n = width[f[p]];
            for (int j = 0; j < 40; j++)
                e.maximum.a[j] = (dep[j] & active) ? 12 : width[j];
            for (int j = 40; j < 64; j++)
                e.maximum.a[j] = 12;
        }
        visit(0, x);
    }
};
// The first six entries of P at a rear triple give the constant
// terms along a cycle of the internal joints. The last six are
// known crossings. The free parameter has alternating sign.
void onecase(int id, int k) {
    StateZ z{};
    for (int t = 0; t < 40; t++) {
        int x = 0, l = 0, h = 3;
        for (int i = 0; i < 6; i++) {
            P[12 * t + i] = x;
            if (i % 2 == 0)
                l = max(l, -x), h = min(h, 3 - x);
            else
                l = max(l, x - 3), h = min(h, x);
            x = 3 - P[12 * t + 6 + i] - x;
        }
        if (x || l > h)
            return;
        z.lo[t] = l;
        z.hi[t] = h;
    }
    // The two nontrivial colour equations on the 30 cubes give
    // the same left sides in different orders. Check both right sides.
    for (int c = 0; c < 30; c++) {
        int a = 0;
        for (int i = 0; i < 4; i++)
            a += P[grid[c][13 + 3 * i]] - P[grid[c][1 + 3 * i]];
        eq[c] = a;
    }
    for (int c = 0; c < 30; c++) {
        int a = 0;
        for (int i = 0; i < 4; i++)
            a += P[grid[c][14 + 3 * i]] - P[grid[c][2 + 3 * i]];
        if (a != eq[partner[c]])
            return;
    }
    int p = 0;
    for (int c = 0; c < 30; c++) {
        offset[c] = state_label(c);
        int q = partner[c];
        if (c < q) {
            sweep[p++] = c;
            sweep[p++] = q;
        }
    }
    assert(p == 30);
    z.solve(id, k);
}
void init() {
    read_geometry();
    for (auto &g : grid)
        for (auto &x : g)
            cin >> x;

    for (auto &v : un)
        for (auto &x : v)
            cin >> x;
    int sz[40]{};
    for (int c = 0; c < 30; c++) {
        for (int i = 0; i < 4; i++) {
            int a = grid[c][1 + 3 * i], b = grid[c][14 + 3 * i];
            assert(a % 12 < 6 && a % 2 == 0 && b % 12 < 6 && b % 2);
            eq0[c][i] = a / 12;

            assert(sz[a / 12] < 3);
            sz[a / 12]++;
        }
        sort(begin(eq0[c]), end(eq0[c]));
    }
    for (int x : sz)
        assert(x == 3);
    for (auto &row : eq0)
        assert(adjacent_find(begin(row), end(row)) == end(row));
    assert(cin);
    makelookup();
    initZ();
}
// The integer variant is encoded in base three, first atom first.
void verify(int id, int k, const int *atoms, int t) {
    fill_n(P, 480, 1);
    int j = k;
    for (int a = 0; a < t; a++) {
        int i = atoms[a];
        int u = i / 3;
        int m = j % 3;
        j /= 3;
        int b = i % 3;
        int y = m == 2 ? b : m + (m >= b);
        for (int z = 0; z < 3; z++)
            P[un[u][z]] = (z == b) + 2 * (y == z);
    }
    assert(!j);
    onecase(id, k);
}

} // namespace flow

namespace gs {
using U = unsigned;

using group = vector<int>;
int atom[720][240], perm[720][20];
U code[240];
int cells[20][4], belong[80];
int case_id;
int records;
long long nleaf, legal, nodes2, examined, passed;
struct Vec {
    uint16_t a[60]{};

    Vec operator+(const Vec &w) const {
        Vec s;
        for (int i = 0; i < 60; ++i)
            s.a[i] = a[i] + w.a[i];

        return s;
    }
};
// Words 0..719 are 240 record indices times three variants.
// Word 720 is the zero contribution for an unchanged corner.
Vec values[721];
void init() {
    for (auto &x : code)
        cin >> x;
    for (auto &g : atom)
        for (auto &x : g)
            cin >> x;
    for (int f = 0; f < 2; f++) {
        int n;
        cin >> n;
        assert(n == (f ? 31 : 29));
        for (int i = 0; i < 720; i++)
            for (int j = 0; j < n; j++)
                cin >> values[i].a[29 * f + j];
    }

    flow::init();
    // Each group of four uses a single unordered triple of the other six bells.
    group idx(80);
    iota(idx.begin(), idx.end(), 0);
    for (int i = 0; i < 80; i++)
        for (int j = 0; j < i; j++) {
            bool together = flow::un[i][0] / 12 == flow::un[j][0] / 12;
            for (int k = 0; k < 3; k++)
                if (code[3 * i] == code[3 * j + k])
                    together = true;
            if (together && idx[i] != idx[j])
                replace(idx.begin(), idx.end(), int(idx[i]), int(idx[j]));
        }
    map<int, group> sets;
    for (int i = 0; i < 80; i++)
        sets[idx[i]].push_back(i);
    assert(sets.size() == 20);
    int z = 0;
    for (auto [v, g] : sets) {
        assert(g.size() == 4);
        for (int i = 0; i < 4; i++)
            belong[cells[z][i] = g[i]] = z;
        ++z;
    }
    for (int g = 0; g < 720; g++) {
        U mask = 0;
        for (int j = 0; j < 20; j++) {
            int t = belong[atom[g][3 * cells[j][0]] / 3];
            perm[g][j] = t;
            mask |= 1 << t;
            for (int a : cells[j])
                for (int b = 0; b < 3; b++)
                    assert(belong[atom[g][3 * a + b] / 3] == t);
        }
        assert(mask == (1u << 20) - 1);
    }
}

// Enumerate support orbits and keep their stabilisers.
struct Case {
    U mask;
    group stab;
};
U image(U mask, int g) {
    U y = 0;
    while (mask) {
        y |= 1u << perm[g][countr_zero(mask)];
        mask &= mask - 1;
    }
    return y;
}
vector<Case> cases(int lo, int hi) {
    vector<char> seen(1 << 20);
    vector<Case> C;
    for (int j = lo; j <= hi; j++)
        for (U mask = 1; mask < (1u << 20); mask++) {
            if (seen[mask] || popcount(mask) != j)
                continue;
            C.push_back({mask, {}});
            Case &c = C.back();
            int n = 0;
            for (int g = 0; g < 720; g++) {
                U v = image(mask, g);
                if (!seen[v]) {
                    n++;
                    seen[v] = 1;
                }
                if (v == mask)
                    c.stab.push_back(g);
            }
            assert(n * c.stab.size() == 720);
        }
    return C;
}
// Column elimination over either field. Keep the old basis first.
// Coordinates recorded at insertion time stay valid after extension.
template <int p, int n, int base> struct Field {
    int rank = 0;
    int first[32];
    int v[32][32]{};
    int apply(const Vec &z, Vec *out = nullptr, bool extend = false) {
        int y[32]{};
        for (int i = 0; i < n; i++)
            y[i] = z.a[i + base];
        for (int i = 0; i < rank; i++) {
            int x = y[first[i]];
            if (out)
                out->a[i + base] = x;
            if (x)
                for (int j = first[i]; j < n; j++)
                    y[j] = (y[j] + (p - x) * v[i][j]) % p;
        }
        int k = 0;
        while (k < n && !y[k])
            k++;
        if (k == n)
            return 0;
        if (!extend)
            return 1;
        int inv = 1;
        while ((inv * y[k]) % p != 1)
            inv++;
        for (int i = k; i < n; i++)
            v[rank][i] = inv * y[i] % p;
        first[rank++] = k;
        return 1;
    }
};
struct Basis {
    Field<29, 29, 0> a;
    Field<3, 31, 29> b;
    void add(const Vec &w) {
        a.apply(w, nullptr, true);
        b.apply(w, nullptr, true);
    }
    Vec coords(const Vec &v) {
        Vec z;
        int u = a.apply(v, &z), w = b.apply(v, &z);
        assert(!u && !w);

        return z;
    }
};
group unit[20];
void units() {
    for (int i = 0; i < 20; i++) {
        Basis test;
        for (int j : cells[i])
            for (int k = 0; k < 9; k++) {
                int t = j * 9 + k;
                int r = test.a.rank + test.b.rank;
                test.add(values[t]);
                if (r != test.a.rank + test.b.rank)
                    unit[i].push_back(t);
            }
        assert(test.a.rank == 4 && test.b.rank == 5);
    }
}
void add(Basis &f, int k) {
    for (int v : unit[k])
        f.add(values[v]);
}
// The coordinates added by one site fit in 29^4 * 3^5 states.
// Compress exactly, using a multiple of the modulus for negation.
struct Window {
    int a, b, c, d;
    void start(Basis &f) {
        a = f.a.rank;
        c = f.b.rank + 29;
    }
    void finish(Basis &f) {
        b = f.a.rank;
        d = f.b.rank + 29;
        assert(b - a <= 4 && d - c <= 5);
    }
    U key(const Vec &v, bool negate) const {
        U q = 0;
        for (int i = a; i < b; i++)
            q = q * 29 + (negate ? 2900 - v.a[i] : v.a[i]) % 29;
        for (int i = c; i < d; i++)
            q = q * 3 + (negate ? 300 - v.a[i] : v.a[i]) % 3;
        return q;
    }
};
struct Choice {
    int code[4];
    int w;
};
struct Entry {
    Vec v;
    Choice item;
};
struct Index {
    U key;
    int from, to;
};
Vec raw(const Choice &o) {
    Vec a = values[o.code[0]] + values[o.code[1]] + values[o.code[2]] + values[o.code[3]];
    for (int i = 0; i < 60; i++)
        a.a[i] %= i < 29 ? 29 : 3;
    return a;
}
struct Layer {
    int minw = 5;
    Window h;
    vector<Choice> opts;
    vector<Entry> entries;
    vector<Index> tab;

    vector<Vec> span;

    void restrict_span() {
        Basis f;
        span.clear();
        for (auto &o : opts) {
            Vec x = raw(o);
            int d = f.a.rank + f.b.rank;
            f.add(x);
            if (d != f.a.rank + f.b.rank)
                span.push_back(x);
            if (f.a.rank == 4 && f.b.rank == 5)
                break;
        }
    }
    void addto(Basis &f) {
        for (auto &v : span)
            f.add(v);
    }
    // Intersect this site's list with the span of all the others.
    void get(int j, U mask, int lim) {
        minw = 5;
        opts.clear();
        entries.clear();
        Basis others;
        for (int k = 0; k < 20; k++)
            if (k != j && ((mask >> k) & 1))
                add(others, k);
        Window p;
        p.start(others);
        add(others, j);
        p.finish(others);
        Vec v[4][10];
        for (int q = 0; q < 4; q++)
            for (int l = 0; l < 9; l++)
                v[q][l] = others.coords(values[cells[j][q] * 9 + l]);
        auto use = [&](int a, int b, int c, int d) {
            int ar[] = {a, b, c, d};
            Choice opt;
            opt.w = 0;
            for (int i = 0; i < 4; i++)
                opt.code[i] = ar[i] < 9 ? (opt.w++, cells[j][i] * 9 + ar[i]) : 720;
            minw = min(minw, opt.w);
            opts.push_back(opt);
        };
        for (int a = 0; a < 10; a++)
            for (int b = 0; b < 10; b++)
                for (int c = 0; c < 10; c++) {
                    Vec y = v[0][a] + v[1][b] + v[2][c];
                    int w = (a < 9) + (b < 9) + (c < 9);
                    if (w > lim)
                        continue;
                    if (w && !p.key(y, false))
                        use(a, b, c, 9);
                    if (w < lim)
                        for (int d = 0; d < 9; d++)
                            if (!p.key(y + v[3][d], false))
                                use(a, b, c, d);
                }
    }
    // Group the retained choices by their contributions modulo all
    // sites later in the search. Hash collisions never discard a key.
    void build(Basis &space) {
        entries.clear();
        h.start(space);
        addto(space);
        h.finish(space);
        vector<pair<U, int>> order;
        auto fill = [&](const Choice &o) { return space.coords(raw(o)); };
        for (int i = 0; i < (int)opts.size(); i++) {
            auto &o = opts[i];
            assert(o.w == minw);
            order.emplace_back(h.key(fill(o), false), i);
        }
        sort(order.begin(), order.end());
        int slots = 1;
        while (slots < (int)order.size() * 2)
            slots *= 2;
        tab.assign(slots, {~0u, -1, -1});
        for (auto [g, i] : order) {
            auto &o = opts[i];
            auto &e = tab[locate(g)];
            if (e.key == ~0u) {
                e = {g, int(entries.size()), int(entries.size())};
            }
            e.to++;
            entries.push_back({fill(o), o});
        }
    }
    int locate(U x) const {
        U i = (x * 2654435769u) & (tab.size() - 1);
        while (tab[i].key != ~0u && tab[i].key != x)
            i = (i + 1) & (tab.size() - 1);
        return i;
    }
};
Layer layers[20];
int order[20], size0;
group stabilizer;
int selected[20][4];
void take() {
    nleaf++;
    int v[80], n = 0;
    U xor0 = 0;
    for (int j = 0; j < size0; j++)
        for (int k : selected[j])
            if (k < 720) {
                v[n++] = k;
                xor0 ^= code[k / 3];
            }
    assert(n == records);
    if (xor0)
        return;
    sort(v, v + n);
    legal++;
    int a[24], k = 0;
    for (int j = n - 1; j >= 0; j--) {
        a[j] = v[j] / 3;
        k = k * 3 + v[j] % 3;
    }
    if (stabilizer.size() > 1)
        for (int g : stabilizer) {
            int u[24];
            for (int i = 0; i < n; i++)
                u[i] = atom[g][a[i]];
            sort(u, u + n);
            if (lexicographical_compare(u, u + n, a, a + n))
                return;
        }
    passed++;
    flow::verify(case_id, k, a, n);
}

void go(int d, int weight, const Vec &sum) {
    nodes2++;
    if (d == size0) {
        assert(!weight);
        take();
        return;
    }
    auto &u = layers[order[d]];
    U target = u.h.key(sum, true);
    const auto &r = u.tab[u.locate(target)];
    if (r.from < 0)
        return;

    for (int j = r.from; j < r.to; j++) {
        auto &e = u.entries[j];

        for (int k = 0; k < 4; k++)
            selected[d][k] = e.item.code[k];
        go(d + 1, weight - e.item.w, sum + e.v);
    }
}
vector<Choice> allopts[20][5];
int assigned[20], seq0[20];
int ways = 0;
// Fix the weights, then choose a site order. A rank increment
// favours early restriction. The exact values of the scores do not
// enter any pruning rule.
void descend() {
    for (int i = 0; i < size0; i++) {
        int k = order[i] = seq0[i];
        auto &e = layers[k];
        e.minw = assigned[k];
        e.opts = allopts[k][assigned[k]];
    }
    ++ways;
    for (int d = 0; d < size0; d++) {
        auto &e = layers[order[d]];
        e.restrict_span();
    }
    for (int d = 0; d < size0; d++) {
        int pos = -1;
        double best = 1.e100;
        for (int i = d; i < size0; i++) {
            Basis q;
            for (int j = d; j < size0; j++)
                if (i != j)
                    layers[order[j]].addto(q);
            int a = q.a.rank, b = q.b.rank;
            auto &e = layers[order[i]];
            e.addto(q);
            double score = e.opts.size();
            for (int j = a; j < q.a.rank; j++)
                score *= .12;
            for (int j = b; j < q.b.rank; j++)
                score *= .77;
            if (score < best)
                best = score, pos = i;
        }
        swap(order[d], order[pos]);
    }
    Basis space;

    for (int d = size0 - 1; d >= 0; d--) {
        auto &e = layers[order[d]];
        e.build(space);
    }
    go(0, records, {});
}
// The canonical order compares support first, then the vector of
// weights, then the sorted parity list. All integer variants survive.
void weights(int pos, int left, const group &st) {
    if (pos == size0) {
        assert(left == 0);
        stabilizer.clear();
        for (int g : st) {
            bool same = true;
            for (int k = 0; k < size0; k++) {
                int j = seq0[k];
                int q = assigned[perm[g][j]] - assigned[j];
                if (q < 0)
                    return;
                if (q > 0) {
                    same = false;
                    break;
                }
            }
            if (same)
                stabilizer.push_back(g);
        }
        assert(stabilizer.size());
        descend();
        return;
    }
    int j = seq0[pos];
    for (int w = max(1, left - 4 * (size0 - 1 - pos)); w <= min(4, left - size0 + pos + 1); w++) {
        if (allopts[j][w].empty())
            continue;
        assigned[j] = w;
        weights(pos + 1, left - w, st);
    }
}
void solve(const Case &C) {
    U mask = C.mask;
    int w = 0;
    size0 = 0;
    for (int i = 0; i < 20; i++)
        if ((mask >> i) & 1) {
            auto &e = layers[i];
            e.get(i, mask, min(4, records - popcount(mask) + 1));
            w += e.minw;
            if (e.minw >= 5 || w + popcount(mask) - 1 - size0 > records)
                return;
            seq0[size0++] = i;
            for (auto &g : allopts[i])
                g.clear();
            for (auto &c : e.opts)
                allopts[i][c.w].push_back(c);
        }
    examined++;
    weights(0, records, C.stab);
}
} // namespace gs
} // namespace
int main(int argc, char **argv) {
    using namespace gs;
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 4);
    records = stoi(argv[1]);
    assert(records >= 1 && records <= 18);
    int id = stoi(argv[2]), parts = stoi(argv[3]);
    assert(id >= 0 && id < parts);
    init();
    units();
    auto all = cases((records + 3) / 4, records);
    int completed = 0;
    for (case_id = id; case_id < (int)all.size(); case_id += parts) {
        solve(all[case_id]);
        completed++;
    }
    cerr << records << " " << id << " " << parts << " " << all.size() << " " << completed << " "
         << examined << " " << ways << " " << nodes2 << " " << nleaf << " " << legal << " "
         << passed << " " << flow::tick << " " << flow::fields << " " << flow::pres << " "
         << flow::hits << "\n";
}
