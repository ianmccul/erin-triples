// Branch advice for the three-part calculation. Adapted from
// start_symmetry.cpp. None of the answer depends on the correctness
// of this heuristic. The Lean checker tries all three choices at
// each branching point and repeats each claimed failed trial.
#include <algorithm>
#include <bit>
#include <cassert>
#include <climits>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <map>
#include <cstdio>
#include <ctime>
#include <string>
#include <vector>
using namespace std;
constexpr int D = 1024, MN = 280;
constexpr int MX = 3 * MN, MC = 2 * MN + 2, MT = MC;
int N, U, L;
struct Rule {
    uint16_t more, score;
};
struct Links {
    uint16_t l0, l1, l2, b0, b1, b2, ord0, ord1;
};
alignas(64) Rule impl[MT * 4096];
alignas(64) Links ed[2 * D];
alignas(64) int child[MC][12];
uint16_t strength[MT * 4096][6][2];
unsigned initial[MC];
vector<int> forced;
// Limit the number of trial suffixes at each node.
// It only affects propagation effort and the choice of the next branch.
#ifndef ERIN_PROBES
#define ERIN_PROBES 40
#endif
constexpr int maxk = ERIN_PROBES;
static_assert(maxk > 0);
using mask = uint64_t;
map<pair<int, mask>, int> kinds;
// The bit at index z in allowed says whether the local choice z is
// permitted. Form a table indexed by the six true bits and six false bits.
// The intersection of the remaining choices gives all forced literals.
int rules(int len, mask allowed) {
    auto [it, created] = kinds.emplace(make_pair(len, allowed), int(kinds.size()) * 4096);
    int pos = it->second;
    if (!created)
        return pos;
    int all = (1 << len) - 1;
    assert(len == 6 || (allowed >> (1 << len)) == 0);
    for (int x = 0; x < 4096; x++) {
        int w = 0, save = 4095;
        for (mask c = allowed; c; c &= c - 1) {
            int z = countr_zero(c);
            int f = z | ((all ^ z) << 6);
            if ((f & x) == x) {
                w++, save &= f;
            }
        }
        double b = w ? log2(popcount(allowed) / double(w)) : 0.;
        int g = int(round(10000 * b / 36)) + int(.3 * int(1000 * b));
        impl[pos + x] = {uint16_t(w ? (save ^ x) : 32768), uint16_t(g)};
    }
    for (int x = 0; x < 4096; x++) {
        int g = impl[pos + x].score;
        for (int b = 0; b < 6; b++)
            for (int y = 0; y < 2; y++) {
                int n = popcount(unsigned(impl[pos + (x | (1 << (b + 6 * y)))].more));
                strength[pos + x][b][y] = max(1, 400 * n + g * 12 / 100);
            }
    }
    return pos;
}
void init() {
    int R, t;
    cin >> N >> R >> t;
    assert(cin && N > 0 && N <= MN && R >= 0 && R <= MN && t >= 0 && t <= N);
    // R joint constraints followed by N exactly-one constraints (mask 22).
    U = 3 * N;
    L = R + N;
    forced.resize(t);
    for (int &s : forced) {
        cin >> s;
        assert(cin && s >= 0 && s < U);
    }
    vector<pair<int, int>> links[MX];
    for (int i = 0; i < L; i++) {
        int w = 3;
        mask allowed = 22;
        if (i < R)
            cin >> w >> allowed;
        assert(cin && w >= 0 && w <= 6);
        initial[i] = rules(w, allowed);
        for (int j = 0; j < w; j++) {
            int r = (i - R) * 3 + j;
            if (i < R)
                cin >> r;
            assert(0 <= r && r < U);
            if (i < R)
                links[r].emplace_back(i, j);
            for (int y = 0; y < 2; y++)
                child[i][j + 6 * y] = r + y * D;
        }
    }
    assert(cin);
    // Zero-bit dummy constraints pad a variable with fewer than two joints.
    initial[L] = initial[L + 1] = rules(0, 1);
    for (int r = 0; r < U; r++) {
        auto &b = links[r];
        assert(b.size() <= 2);
        while (b.size() < 2)
            b.emplace_back(L + b.size(), 0);
        b.emplace_back(R + r / 3, r % 3);
        auto [i, j] = b[0];
        auto [k, l] = b[1];
        auto [m, n] = b[2];
        assert(i != k && k != m && m != i);
        for (int y = 0; y < 2; y++) {
            auto &t = ed[r + y * D];
            t.l0 = i;
            t.b0 = i >= L ? 0 : 1 << (j + 6 * y);
            t.ord0 = j;
            t.l1 = k;
            t.b1 = k >= L ? 0 : 1 << (l + 6 * y);
            t.ord1 = l;
            t.l2 = m;
            t.b2 = 1 << (n + 6 * y);
        }
    }
}
// Assignment trail. Each variable updates all three of its incidence
// entries, including on failure, so undo can just remove those three bits.
struct Store {
    uint8_t is[MX]{};
    unsigned a[MC]{};
    int n = 0, score = 0;
    int list[MX];
    Store() { copy_n(initial, L + 2, a); }
    inline bool prop(int start) {
        // At most three lists per newly assigned variable, five other
        // forced literals per list. Duplicates are discarded when popped.
        constexpr int capacity = 16384;
        static_assert(1 + 15 * MX < capacity);
        int todo[capacity], size = 1;
        todo[0] = start;
        while (size) {
            int s = todo[--size], x = s & (D - 1), val = 1 + (s >= D);
            if (is[x]) {
                if (is[x] != val)
                    return false;
                continue;
            }
            is[x] = val;
            list[n++] = s;
            const auto e = ed[s];
            unsigned x0 = a[e.l0], x1 = a[e.l1], x2 = a[e.l2];
            unsigned y0 = x0 | e.b0, y1 = x1 | e.b1, y2 = x2 | e.b2;
            Rule h0 = impl[y0], h1 = impl[y1], h2 = impl[y2];
            a[e.l0] = y0;
            a[e.l1] = y1;
            a[e.l2] = y2;
            score +=
                h0.score + h1.score + h2.score - impl[x0].score - impl[x1].score - impl[x2].score;
            unsigned any = h0.more | h1.more | h2.more;
            if (any) {
                if (any >= 32768)
                    return false;
                for (unsigned m = h0.more; m; m &= m - 1)
                    todo[size++] = child[e.l0][countr_zero(m)];
                for (unsigned m = h1.more; m; m &= m - 1)
                    todo[size++] = child[e.l1][countr_zero(m)];
                for (unsigned m = h2.more; m; m &= m - 1)
                    todo[size++] = child[e.l2][countr_zero(m)];
                assert(size < capacity);
            }
        }
        return true;
    }
    inline void undo(int m, int z) {
        while (n > m) {
            int s = list[--n];
            is[s & (D - 1)] = 0;
            const auto e = ed[s];
            a[e.l0] ^= e.b0;
            a[e.l1] ^= e.b1;
            a[e.l2] ^= e.b2;
        }
        score = z;
    }
};
struct Node {
    int n = 0, option[3]{}, gain[3]{};
};
// Scores choose a branching variable only. They never rule out a value.
double value(int n, int a, int b, int c) {
    constexpr double f = 1.65 * 1.65 * 1.65 * 1.65 * 1.65 * 1.e-5;
    return -exp(-f * a) - exp(-f * b) - (n == 3 ? exp(-f * c) : 0);
}
int candidates(Store &a, int *ord) {
    int sc[MN], n = 0;
    for (int i = 0; i < N; i++) {
        if ((a.a[L - N + i] & 7) != 0)
            continue;
        int pos[3]{}, neg[3]{}, sum = 0, nf = 0;
        for (int r = 3 * i; r < 3 * i + 3; r++) {
            if (a.is[r])
                continue;
            auto e = ed[r];
            auto b = strength[a.a[e.l0]][e.ord0], c = strength[a.a[e.l1]][e.ord1];
            pos[nf] = b[0] + c[0];
            neg[nf] = b[1] + c[1];
            sum += neg[nf++];
        }
        int peak = 0, tot = 0, mi = INT_MAX;
        for (int j = 0; j < nf; j++) {
            int g = sum + pos[j] - neg[j];
            peak = max(peak, g);
            tot += g;
            mi = min(g, mi);
        }

        sc[i] = peak * 2 + tot + mi + (nf == 2 ? 900 : 0);
        ord[n++] = i;
    }
    assert(n > 0);
    if (n > maxk)
        nth_element(ord, ord + maxk, ord + n, [&](int x, int y) { return sc[x] > sc[y]; });
    return min(n, maxk);
}
namespace {
FILE *out;
long failures, branches, terminals;

void put(int x) {
    assert(0 <= x && x < 126*126);
    fputc(1 + x % 126, out);
    fputc(1 + x / 126, out);
}

// -1 dead end, -2 full assignment, otherwise the number to split on.
int question(Store &s, bool record) {
    int ord[MN];
    while (s.n < U) {
        int l = candidates(s, ord);
        bool change = false;
        double best = -1e100;
        int pick = -1;
        for (int j = 0; j < l; ++j) {
            int i = ord[j];
            if (s.a[L-N+i] & 7)
                continue;
            int m = s.n, z = s.score;
            Node d;
            for (int r = i*3; r < i*3+3; ++r)
                if (!s.is[r])
                    d.option[d.n++] = r;
            assert(d.n == 2 || d.n == 3);
            int fail = -1;
            for (int k = 0; k < d.n; ++k) {
                int r = d.option[k];
                if (!s.prop(r)) {
                    s.undo(m, z);
                    fail = r;
                    break;
                }
                d.gain[k] = s.score - z;
                s.undo(m, z);
            }
            if (fail >= 0) {
                if (record) {
                    put(fail);
                    ++failures;
                }
                if (!s.prop(fail+D))
                    return -1;
                change = true;
            } else if (!change) {
                double v = value(d.n, d.gain[0], d.gain[1], d.gain[2]);
                if (v > best) {
                    pick = i;
                    best = v;
                }
            }
            if (s.n == U)
                break;
        }
        if (!change) {
            assert(pick >= 0);
            return pick;
        }
    }
    return -2;
}

void expand(Store &s) {
    int i = question(s, true);
    if (i == -1)
        return;
    if (i == -2) {
        put(1400);
        ++terminals;
        return;
    }
    put(1120+i);
    ++branches;
    int m = s.n, z = s.score;
    for (int j = 0; j < 3; ++j) {
        int r = 3*i+j;
        if (!s.is[r] && s.prop(r))
            expand(s);
        s.undo(m, z);
    }
}

// A suggested subdivision for distributing the computation.
// A leaf of the plan, including every apparent dead end, becomes
// a separate proof obligation. No search outcome is used here.
void plan(Store &s, int depth) {
    int i = depth > 0 ? question(s, false) : -1;
    if (i < 0) {
        cout << "- ";
        return;
    }
    cout << i << ' ';
    int m = s.n, z = s.score;
    for (int j = 0; j < 3; ++j) {
        if (s.prop(3*i+j))
            plan(s, depth-1);
        else
            cout << "- ";
        s.undo(m, z);
    }
}
} // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 2);
    bool split = string(argv[1]) == "--plan";
    init();
    assert(N == 280 && L == 560 && forced.empty());
    Store base;
    for (int i = 0; i < L; ++i)
        assert(impl[base.a[i]].more == 0);
    int n;
    int q = 0;
    auto t = clock();
    if (!split) {
        out = fopen(argv[1], "wb");
        assert(out);
    }
    while (cin >> n) {
        Store root = base;
        bool ok = true;
        for (int i = 0; i < n; ++i) {
            int x;
            cin >> x;
            assert(cin && x >= 0 && x < U);
            if (ok)
                ok = root.prop(x);
        }
        if (split) {
            if (ok)
                plan(root, 4);
            else
                cout << "- ";
            cout << '\n';
        } else if (ok) {
            expand(root);
        }
        ++q;
    }
    assert(cin.eof());
    if (split)
        return 0;
    assert(q == 1 && !ferror(out));
    int res = fclose(out);
    assert(!res);
    cout << failures << ' ' << branches << ' ' << terminals << ' '
         << double(clock()-t) / CLOCKS_PER_SEC << '\n';
}
