// Counts invariant under a subgroup of order six. The representatives
// used at the first stage are discarded for the full test.
// See six_sections.py and count-sections.md.
#include "parity_domains.hpp"
#include <cmath>
#include <climits>
#include <unordered_set>
using namespace std;

namespace {
int incidence[cubes][slots];

void read_restore(int m) {
    read_geometry();
    for (auto &row : incidence)
        for (int &j : row) {
            cin >> j;
            assert(cin && 0 <= j && j < m);
        }
    for (int c = 0; c < cubes; c++)
        for (int i = 0; i < slots; i++) {
            auto j = links[c][i];
            assert(incidence[c][i] == incidence[j.cube][j.slot]);
        }
}

// This repeats the full seventy-cube test used in count_sections.cpp.
bool restore(const string &digits) {
    State state;
    for (int c = 0; c < cubes; c++) {
        unsigned key = 0, parity = 0;
        for (int i = 0; i < slots; i++) {
            unsigned bit = (digits[incidence[c][i]] - '0') & 1;
            parity |= bit << i;
            if (i < 21 && i % 3 != 2)
                key |= bit << (2 * (i / 3) + i % 3);
        }
        const auto &d = table[key];
        assert(d.parity == parity);
        active[c] = &d;
        Mask choices = d.all;
        for (int i = 0; i < slots; i++) {
            Mask low = d.slot[i].small;
            choices &= digits[incidence[c][i]] >= '2' ? ~low : low;
        }
        if (!choices)
            return false;
        state[c] = choices;
    }
    exclude_reference = false;
    if (!search(state, Queue{(Mask(1) << cubes) - 1}))
        return false;
    cout << "solution " << digits;
    for (int c = 0; c < cubes; c++)
        cout << ' ' << active[c]->encoding[first(state[c])];
    cout << '\n';
    return true;
}
uint64_t visited_restore() {
    return nodes;
}
} // namespace

namespace projection {
using U = uint64_t;
constexpr int F = 1024, MV = 512, MR = 512, G = 16, UMAX = 9, BAD = 32768;
// N is the number of suffixes on the free representatives, M the
// number of joint orbits, K the number of smaller cube orbits.
int section, N, M, K, V, R, group_size[G], seg[G];
constexpr int optk = 8;
struct Domain {
    U bit[UMAX];
};
struct Entry {
    int id, rule;
    Domain filter[64];
};
struct Link {
    uint16_t j, v;
};
struct Rule {
    int more, gain;
};
struct Port {
    int kind, arity, x[12], small[2], nc;
    Rule *rule;
} port[MR];
vector<int> around[G];
int lens[MV];
Link touch[MV][3];
Rule basic[4][4096];
vector<Entry> block;
int digit(int i) {
    return 1 << i;
}
int tritcode(int a) {
    return (a & 7) | ((a >> 3) & 56);
}
// A partial assignment has six positions for forced ones and
// six for forced zeros. For each partial assignment record the bits
// common to every extension, or BAD if there is no extension.
void tables() {
    for (int k = 0; k < 4; k++) {
        int len = (k == 1 || k == 2) ? 6 : 3;
        int lim = (1 << len) - 1;
        vector<int> good;
        for (int i = 0; i <= lim; i++) {
            int n = popcount(unsigned(i & 7));
            if (k == 3 && n != 1)
                continue;
            if ((k == 1 || k == 2) && n != popcount(unsigned(i >> 3)))
                continue;
            if (k == 2 && n == 1 && (i & 7) == (i >> 3))
                continue;
            good.push_back(i | ((lim ^ i) << 6));
        }
        for (int z = 0; z < 4096; z++) {
            int common = 4095, num = 0;
            for (int w : good)
                if ((w & z) == z) {
                    common &= w;
                    ++num;
                }
            basic[k][z] = {num ? (common ^ z) : BAD,
                           num ? int(500 * log2(good.size() / double(num))) : 0};
        }
    }
}
int add(int k, vector<int> xs) {
    int j = R++;
    Port &a = port[j];
    a.arity = xs.size();
    a.kind = k;
    a.rule = basic[k >= 4 ? 0 : k];
    for (int i = 0; i < a.arity; i++) {
        int x = xs[i];
        assert(x >= 0 && x < V && lens[x] < 3);
        a.x[i] = x;
        a.x[i + 6] = x + F;
        touch[x][lens[x]++] = {uint16_t(j), uint16_t(1 << i)};
    }
    return j;
}
// A smaller cube orbit carries the set of possible integer count
// patterns. A group of three bits specifies the selected starts
// on the neighbouring free cube. Between two small orbits it just
// encodes their common count in unary (proxy=true).
// Precompute the set of patterns supporting each partial assignment.
void local(int j, int g, string key, bool proxy) {
    assert(0 <= g && g < K && port[j].nc < 2);
    int b = block.size();
    port[j].small[port[j].nc++] = b;
    around[g].push_back(b);
    Entry a = {};
    a.id = g;
    a.rule = j;
    assert(key.size() == unsigned(group_size[g]));
    for (int i = 0; i < group_size[g]; i++) {
        int k = key[i] - '0', w = (k < 4 ? k : 1);
        assert(0 <= k && k <= (proxy ? 3 : 6));
        for (int t = 0; t < 8; t++)
            if (popcount(unsigned(t)) == w && (k < 4 || t != (1 << (k - 4))) &&
                (!proxy || t == digit(k) - 1)) {
                int z = t | ((7 ^ t) << 3);
                for (int r = z;; r = (r - 1) & z) {
                    a.filter[r].bit[i / 64] |= 1ull << (i & 63);
                    if (r == 0)
                        break;
                }
            }
    }
    block.push_back(a);
}
void init() {
    tables();
    cin >> section >> N >> M >> K;
    assert(cin && section >= 74 && section <= 81 && N > 0 && 3 * N <= MV && M > 0 && M + N <= MR &&
           K > 0 && K < G);
    V = 3 * N;
    for (int i = 0; i < K; i++) {
        cin >> group_size[i];
        seg[i] = (group_size[i] + 63) / 64;
        assert(group_size[i] > 0 && group_size[i] < 580 && seg[i] <= UMAX);
    }
    for (int j = 0; j < M; j++) {
        int k;
        cin >> k;
        assert(0 <= k && k <= 4);
        if (k < 3) {
            vector<int> a(6);
            for (int &x : a)
                cin >> x;
            if (!k)
                a.resize(3);
            add(k, a);
        } else if (k == 3) {
            int p, q;
            string a, b;
            cin >> p >> q >> a >> b;
            int z = V;
            V += 3;
            assert(V <= MV);
            add(4, {z, z + 1, z + 2});
            local(j, p, a, true);
            local(j, q, b, true);
        } else {
            int x, y, z, p;
            string a;
            cin >> x >> y >> z >> p >> a;
            add(4, {x, y, z});
            local(j, p, a, false);
        }
        assert(cin && R == j + 1);
    }
    for (int i = 0; i < N; i++)
        add(3, {3 * i, 3 * i + 1, 3 * i + 2});
    assert(V <= MV && R <= MR);
    for (int r = 0; r < V; r++) {
        int l = (r < 3 * N ? 3 : 1);
        assert(l == lens[r]);
    }
}
int totalbits(Domain &d, int n) {
    int count = 0;
    for (int i = 0; i < n; i++)
        count += popcount(d.bit[i]);
    return count;
}
int penalty[G][580];
inline bool both(const Domain &a, const Domain &b, int n) {
    U w = 0;
    for (int i = 0; i < n; i++)
        w |= a.bit[i] & b.bit[i];
    return w;
}
// A free start bit occurs in two faces and one suffix. A proxy bit
// occurs in a single face, with two smaller domains attached.
// The variable index plus F denotes a forced zero.
struct State {
    uint16_t done[MR]{};
    uint8_t val[MV]{};
    Domain D[G]{};
    int count = 0, score = 0;
    bool prop(int seed) {
        int work[MV * 24], m = 0;
        auto push = [&](int x) {
            assert(m < MV * 24);
            work[m++] = x;
        };
        unsigned changed = 0;
        if (seed < 0) {
            changed = (1 << K) - 1;
            for (int k = 0; k < K; k++) {
                for (int i = 0; i < group_size[k]; i++)
                    D[k].bit[i / 64] |= 1ull << (i & 63);
                for (int i = 1; i <= group_size[k]; i++)
                    penalty[k][i] = int(500 * log2(group_size[k] / double(i)));
            }
        } else
            push(seed);
        do {
            while (m) {
                int s = work[--m], x = s & (F - 1);
                int neg = s >= F;
                if (val[x]) {
                    if (val[x] != 1 + neg)
                        return false;
                    continue;
                }
                val[x] = 1 + neg;
                count++;
                for (int q = 0; q < lens[x]; q++) {
                    auto [j, bit] = touch[x][q];
                    Port &p = port[j];
                    unsigned z = done[j];
                    int r = z | (bit << (6 * neg));
                    done[j] = r;
                    auto [need, gain] = p.rule[r];
                    if (need == BAD)
                        return false;
                    score += gain - p.rule[z].gain;
                    for (unsigned h = need; h; h &= h - 1)
                        push(p.x[countr_zero(h)]);
                    for (int f = 0; f < p.nc; f++) {
                        auto &a = block[p.small[f]];
                        auto &d = D[a.id];
                        auto &mask = a.filter[tritcode(r)];
                        U any = 0;
                        int g = a.id;
                        for (int i = 0; i < seg[g]; i++) {
                            any |= (d.bit[i] &= mask.bit[i]);
                        }
                        if (!any)
                            return false;
                        // This port must be checked even if no patterns were removed.
                        changed |= digit(g);
                    }
                }
            }
            // Whenever a face changes, intersect the other faces with
            // the supported patterns at this small orbit.
            while (changed) {
                int g = countr_zero(changed);
                changed &= changed - 1;
                for (int b : around[g]) {
                    auto &a = block[b];
                    int j = a.rule, h = tritcode(done[j]);
                    unsigned avail = (~(h | (h >> 3))) & 7;
                    for (; avail; avail &= avail - 1) {
                        int i = countr_zero(avail);
                        if (!both(D[g], a.filter[h | digit(i)], seg[g]))
                            push(port[j].x[i + 6]);
                        if (!both(D[g], a.filter[h | digit(i + 3)], seg[g]))
                            push(port[j].x[i]);
                    }
                }
            }
        } while (m);
        return true;
    }
    int measure() {
        int r = score;
        for (int g = 0; g < K; g++)
            r += penalty[g][totalbits(D[g], seg[g])];
        return r;
    }
};
struct Node {
    int n = 0, option[3]{}, gain[3]{};
};
long long nodes = 0, leaves = 0;
// Try each remaining rotation of a suffix. A contradiction removes
// that rotation and a bit common to all options must be set.
// Scores are used only to choose the next suffix to branch on.
int probe(State &u, Node &pick) {
    while (true) {
        if (u.count == V)
            return -2;
        int n = 0;
        pair<int, int> ord[MV];
        for (int i = 0; i < N; i++) {
            if (u.done[M + i] & 7)
                continue;
            int v = u.done[M + i] ? 1000 : 0;
            for (int k = i * 3; k < i * 3 + 3; k++)
                if (!u.val[k]) {
                    for (int j = 0; j < 2; j++) {
                        auto [e, b] = touch[k][j];
                        int a = u.done[e];
                        if (port[e].kind < 4) {
                            auto h = port[e].rule;
                            v += 300 * (popcount(unsigned(h[a | b].more)) +
                                        popcount(unsigned(h[a | (b << 6)].more))) +
                                 h[a].gain / 10;
                        } else
                            v += popcount(unsigned(a)) * 220;
                    }
                }
            ord[n++] = {-v, i};
        }
        // After all free starts are known, branch on any undecided
        // bit of a unary count.
        if (!n) {
            for (int k = 3 * N; k < V; k++)
                if (!u.val[k]) {
                    pick.n = 2;
                    pick.option[0] = k;
                    pick.option[1] = k + F;
                    return 1;
                }
            abort();
        }
        if (n > optk) {
            nth_element(ord, ord + optk, ord + n);
            n = optk;
        }
        sort(ord, ord + n);
        bool change = false;
        long long best = LLONG_MIN;
        int old = u.measure();
        for (int j = 0; j < n; j++) {
            int i = ord[j].second;
            if (u.done[M + i] & 7)
                continue;
            Node d;
            int first = -1, inter[MV], ct = 0;
            for (int k = i * 3; k < i * 3 + 3; k++)
                if (!u.val[k]) {
                    State w = u;
                    if (!w.prop(k)) {
                        first = k;
                        break;
                    }
                    d.option[d.n] = k;
                    d.gain[d.n++] = w.measure() - old;
                    if (d.n == 1) {
                        for (int y = 0; y < V; y++)
                            if (!u.val[y] && w.val[y])
                                inter[ct++] = y + (w.val[y] - 1) * F;
                    } else {
                        int z = 0;
                        for (int l = 0; l < ct; l++) {
                            int x = inter[l];
                            if (w.val[x & (F - 1)] == 1 + (x >= F))
                                inter[z++] = x;
                        }
                        ct = z;
                    }
                }
            if (first >= 0) {
                if (!u.prop(first + F))
                    return -1;
                change = true;
            } else if (ct) {
                for (int z = 0; z < ct; z++)
                    if (!u.prop(inter[z]))
                        return -1;
                change = true;
            } else if (!change) {
                long long quality = 0;
                for (int z = 0; z < d.n; z++) {
                    long long x = 20000 + d.gain[z];
                    quality -= (1LL << 60) / (x * x);
                }
                if (quality > best) {
                    pick = d;
                    best = quality;
                }
            }
        }
        if (!change) {
            assert(pick.n >= 2);
            return 1;
        }
    }
}
// Each leaf fixes a single count for every orbit. Possibly many
// representative colourings give those counts. Test them only once per
// cache fill. Clearing the cache may repeat a test but can never omit one.
unordered_set<string> seen;
uint64_t tested = 0, found = 0;
int depth_limit = -1;
vector<int> path;
void visit(State &s, int depth) {
    ++nodes;
    Node next;
    int status = depth == depth_limit ? 0 : probe(s, next);
    if (status == -1)
        return;
    if (depth_limit >= 0 && status <= 0) {
        cout << path.size();
        for (int x : path)
            cout << ' ' << x;
        cout << '\n';
        return;
    }
    if (status == -2) {
        ++leaves;
        string digits;
        digits.reserve(M);
        for (int i = 0; i < M; i++) {
            int v = s.done[i], n = popcount(unsigned(v & 7));
            assert(((v | (v >> 6)) & 7) == 7);
            if (port[i].arity == 6)
                assert(n == popcount(unsigned((v >> 3) & 7)));
            digits.push_back('0' + n);
        }
        if (seen.size() >= 262144)
            seen.clear();
        if (seen.insert(digits).second) {
            tested++;
            if (restore(digits))
                found++;
        }
        return;
    }
    assert(status == 1 && next.n >= 2);
    for (int j = 0; j < next.n; j++) {
        int x = next.option[j];
        State copy = s;
        if (!copy.prop(x))
            continue;
        path.push_back(x);
        visit(copy, depth + 1);
        path.pop_back();
    }
}
int run(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (argc == 3 && string(argv[1]) == "--split") {
        depth_limit = stoi(argv[2]);
        assert(0 <= depth_limit && depth_limit <= 20);
    } else
        assert(argc == 1);
    init();
    if (depth_limit < 0)
        read_restore(M);
    State root;
    bool ok = root.prop(-1);
    assert(ok);
    if (depth_limit < 0) {
        int n;
        cin >> n;
        assert(cin && n >= 0 && n <= 20);
        for (int i = 0; i < n; i++) {
            int x;
            cin >> x;
            assert(cin && x >= 0 && x < 2 * F && (x & (F - 1)) < V);
            if (!root.prop(x))
                ok = false;
            assert(ok);
        }
    }
    if (ok)
        visit(root, 0);
    if (depth_limit < 0) {
        cout << "summary " << nodes << ' ' << leaves << ' ' << tested << ' ' << found << ' '
             << visited_restore() << '\n';
    }
    return 0;
}
} // namespace projection
int main(int argc, char **argv) {
    return projection::run(argc, argv);
}
