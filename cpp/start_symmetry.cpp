// Enumerate Erin start sets fixed by a subgroup. See start-symmetry.md.
// Input from start_symmetry.py. Array sizes cover all the cases in the Python
// driver, including a triple transposition with reversal. A variable is a suffix orbit and one of its three rotations.
// Asserted literals are 0..U-1. Add D to negate one.
#include <algorithm>
#include <bit>
#include <cassert>
#include <climits>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
#ifdef ERIN_ALL_SUFFIXES
constexpr int D = 4096, MN = 840;
#else
constexpr int D = 2048, MN = 432;
#endif
constexpr int MX = 3 * MN, MC = 2 * MN + 2, MT = MC;
int N, U, L;
#ifdef ERIN_ALL_SUFFIXES
// For --tables each allowed mask uses both endpoints of every
// matched arc, or just one endpoint at a singleton boundary.
int8_t joint_num[MT * 4096];
#endif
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
long long nodes, leaves;
// Limiting the number of trial suffixes can help on punctured cases.
// It only affects propagation effort and the choice of the next branch.
#ifndef ERIN_PROBES
#define ERIN_PROBES 120
#endif
#ifndef ERIN_COST
#define ERIN_COST 0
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
#ifdef ERIN_ALL_SUFFIXES
        int num = -2;
#endif
        for (mask c = allowed; c; c &= c - 1) {
            int z = countr_zero(c);
            int f = z | ((all ^ z) << 6);
            if ((f & x) == x) {
                w++, save &= f;
#ifdef ERIN_ALL_SUFFIXES
                int count = (popcount(unsigned(z)) + 1) / 2;
                if (num == -2)
                    num = count;
                else if (num != count)
                    num = -1;
#endif
            }
        }
#ifdef ERIN_ALL_SUFFIXES
        joint_num[pos + x] = num;
#endif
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
        constexpr int capacity = (MN > 432 ? 49152 : 24576);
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
// For each tested suffix, try *all* available rotations. A failed trial
// excludes that rotation, and facts shared by every trial are compulsory.
// Return -1 for contradiction, -2 for a complete solution, 1 to branch.
int probe(Store &a, Node &pick) {
    int ord[MN];
    while (a.n < U) {
        int l = candidates(a, ord);
        bool change = false;
        double best = -1e100;
        pick.n = 0;
        for (int j = 0; j < l; j++) {
            int i = ord[j];
            if (a.a[L - N + i] & 7)
                continue;
            int m = a.n, z = a.score;
            Node d;
            for (int r = i * 3; r < i * 3 + 3; r++)
                if (!a.is[r])
                    d.option[d.n++] = r;
            assert(d.n == 2 || d.n == 3);
            int cross[MX], cnt = 0, failed = -1;
            for (int k = 0; k < d.n; k++) {
                if (!a.prop(d.option[k])) {
                    a.undo(m, z);
                    failed = k;
                    break;
                }
                d.gain[k] = a.score - z - ERIN_COST * (a.n - m);
                {
                    if (k == 0) {
                        for (int s = m; s < a.n; s++)
                            cross[cnt++] = a.list[s];
                    } else {
                        int n = 0;
                        for (int s = 0; s < cnt; s++) {
                            int b = cross[s];
                            if (a.is[b & (D - 1)] == 1 + (b >= D))
                                cross[n++] = b;
                        }
                        cnt = n;
                    }
                }
                a.undo(m, z);
            }
            if (failed >= 0) {
                if (!a.prop(d.option[failed] ^ D))
                    return -1;
                change = true;
            } else if (cnt) {
                for (int k = 0; k < cnt; k++)
                    if (!a.prop(cross[k]))
                        return -1;
                change = true;
            } else if (!change) {
                double x = value(d.n, d.gain[0], d.gain[1], d.n == 3 ? d.gain[2] : 0);
                if (x > best) {
                    best = x;
                    pick = d;
                }
            }
            if (a.n == U)
                break;
        }
        if (!change) {
            assert(pick.n > 0);
            return 1;
        }
    }
    return -2;
}

bool seed(Store &u) {
    for (int r : forced)
        if (!u.prop(r))
            return false;
    for (int i = 0; i < L; i++) {
        unsigned m = impl[u.a[i]].more;
        if (m >= 32768)
            return false;
        for (; m; m &= m - 1)
            if (!u.prop(child[i][countr_zero(m)]))
                return false;
    }
    return true;
}

#ifdef ERIN_ALL_SUFFIXES
// Save one witness per complete table of joint counts. Once every
// local rule has a fixed count, finding one witness exhausts the subtree.
set<string> filled;
string counts(const Store &u) {
    string out;
    for (int j = 0; j < L - N; j++) {
        int val = joint_num[u.a[j]];
        if (val < 0)
            return {};
        out.push_back('0' + val);
    }
    return out;
}

bool tables(Store &u, bool fixed = false) {
    ++nodes;
    Node pick;
    int status = probe(u, pick);
    if (status == -1)
        return false;
    if (!fixed) {
        auto a = counts(u);
        if (!a.empty()) {
            if (filled.contains(a))
                return false;
            fixed = true;
        }
    }
    if (status == -2) {
        string a = counts(u);
        assert(!a.empty());
        if (filled.insert(a).second) {
            ++leaves;
            cout << a << " ";
            for (int i = 0; i < N; ++i) {
                unsigned w = u.a[L - N + i] & 7;
                assert(popcount(w) == 1);
                cout << char('0' + countr_zero(w));
            }
            cout << "\n";
        }
        return true;
    }
    int m = u.n, z = u.score;
    for (int i = 0; i < pick.n; ++i) {
        bool done = u.prop(pick.option[i]) && tables(u, fixed);
        u.undo(m, z);
        if (done && fixed)
            return true;
    }
    return false;
}
#endif

// Split only at branch decisions. A trial may have propagated more bits,
// but the chosen positive literals suffice to specify an entire subtree.
int splitDepth = -1;
vector<int> path;
long long tasks = 0;
int mult;
void visit(Store &u, int depth = 0) {
    ++nodes;
    if (depth == splitDepth) {
        ++tasks;
        cout << mult << " " << path.size();
        for (int r : path)
            cout << " " << r;
        cout << "\n";
        return;
    }
    Node p;
    int state = probe(u, p);
    if (state == -1)
        return;
    if (state == -2) {
        if (splitDepth >= 0) {
            ++tasks;
            cout << mult << " " << path.size();
            for (int r : path)
                cout << " " << r;
            cout << "\n";
            return;
        }
        leaves += mult;
        cout << mult << " ";
        for (int i = 0; i < N; i++) {
            unsigned choice = u.a[L - N + i] & 7;
            assert(popcount(choice) == 1);
            cout << char('0' + countr_zero(choice));
        }
        cout << "\n";
        return;
    }
    int n = u.n, z = u.score;
    for (int i = 0; i < p.n; i++) {
        if (u.prop(p.option[i])) {
            if (splitDepth >= 0)
                path.push_back(p.option[i]);
            visit(u, depth + 1);
            if (splitDepth >= 0)
                path.pop_back();
        }
        u.undo(n, z);
    }
}
#ifndef ERIN_AS_LIBRARY
int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
#ifdef ERIN_ALL_SUFFIXES
    if (argc == 2 && string(argv[1]) == "--tables") {
        init();
        Store root;
        if (seed(root))
            tables(root);
        cerr << nodes << " " << leaves << "\n";
        return 0;
    }
#endif
    assert(argc == 1 || (argc == 3 && string(argv[1]) == "--split"));
    if (argc == 3) {
        splitDepth = stoi(argv[2]);
        assert(splitDepth >= 0);
    }
    init();
    Store initialState;
    if (seed(initialState)) {
        int count = 0;
        while (cin >> mult >> count) {
            assert(mult > 0 && count >= 0 && count <= N);
            path.resize(count);
            Store root = initialState;
            bool ok = true;
            for (int &r : path) {
                cin >> r;
                assert(cin && r >= 0 && r < U);
                if (ok)
                    ok = root.prop(r);
            }
            if (ok)
                visit(root);
        }
        assert(cin.eof());
    }
    cerr << nodes << " " << leaves << " " << tasks << "\n";
}
#endif
