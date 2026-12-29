// Check the residual cases from three_alterations.py.
// Each of p copies of a column of the plan must use a new six.
// A change of call can only rotate the last three bells.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
const string rounds = "1234567";
const string last = "1234675"; // C
const int N = 5040;

string product(const string &a, string b) {
    for (auto &x : b)
        x = a[x - '1'];
    return b;
}

string inverse(const string &a) {
    string y = rounds;
    for (int i = 0; i < 7; ++i)
        y[a[i] - '1'] = i + '1';
    return y;
}

string power(const string &a, int k) {
    string y = rounds;
    while (k-- > 0)
        y = product(y, a);
    return y;
}

string conjugate(const string &t, const string &a) {
    return product(inverse(t), product(a, t));
}

int support(const string &a) {
    int y = 0;
    for (int i = 0; i < 7; ++i)
        if (a[i] != i + '1') y |= 1 << i;
    return y;
}

map<string, int> index_of;
array<string, N> row;
array<array<int, 2>, N> next_row;
array<array<int, 2>, N> prev_row;
array<int, N> rear;
vector<int> initial;

void init() {
    string s = rounds;
    int n = 0;
    do {
        // Reverse lexicographic place order groups six rows per suffix.
        string x(s.rbegin(), s.rend());
        row[n] = x;
        index_of.emplace(x, n);
        for (int t = 4; t < 7; ++t)
            rear[n] |= 1 << (x[t] - '1');
        if (rear[n] == support(last)) initial.push_back(n);
        ++n;
    } while (next_permutation(s.begin(), s.end()));
    for (int t = 0; t < N; ++t) {
        next_row[t][0] = index_of.at(product(row[t], "3152746"));
        next_row[t][1] = index_of.at(product(row[t], "3152467"));
    }
    for (int r = 0; r < N; r++)
        for (int j = 0; j < 2; j++)
            prev_row[next_row[r][j]][j] = r;
    assert(n == N && initial.size() == 144);
}

constexpr int size_all = 4 * 840, words = (size_all + 63) / 64;
struct alignas(64) Bits {
    uint64_t w[words];
    bool has(int i) const { return (w[i / 64] >> (i % 64)) & 1; }
    void mark(int i) { w[i / 64] |= 1ULL << (i % 64); }
    void include(const Bits &b) {
        for (int i = 0; i < words; i++)
            w[i] |= b.w[i];
    }
    void intersect(const Bits &b) {
        for (int i = 0; i < words; i++)
            w[i] &= b.w[i];
    }
    template <class F> void difference(const Bits &b, F f) const {
        for (int i = 0; i < words; i++)
            for (uint64_t x = w[i] & ~b.w[i]; x; x &= x - 1)
                f(i * 64 + countr_zero(x));
    }
};
Bits forbidden[size_all];
int orbit4[size_all][24];
vector<int> reps;
void make_orbits() {
    for (int s = 0; s < size_all; s++) {
        string r = row[6 * (s % 840)];
        auto t = r.substr(3);
        int perm[4] = {0, 1, 2, 3};
        int n = 0;
        do {
            for (int z = 0; z < 4; z++)
                r[z + 3] = t[perm[z]];
            orbit4[s][n++] = index_of.at(r) / 6 + (s / 840) * 840;
        } while (next_permutation(perm, perm + 4));
        if (is_sorted(t.begin(), t.end())) reps.push_back(s);
    }
    assert(reps.size() == 140);
}

// Use conflicts valid before testing the order of the calls. At this
// stage simultaneous permutations of the four suffix positions preserve
// all incidences. Every suffix must still have a possible column when
// a specified pair of columns is used.
template <class Search> int set_conflicts(const Search &s, int which, int max_iter = 20) {
    vector<int> candidates[840];
    Bits dead = {};
    for (int h = 0; h < size_all; h++) {
        auto &c = s.col[h / 840][h % 840];
        if ((h / 840) == (3 - which) || c[0] == 840)
            dead.mark(h);
        else
            for (int y : c)
                candidates[y].push_back(h);
    }
    // exclude the column itself only after the conflict test
    for (int h = 0; h < size_all; h++) {
        forbidden[h] = dead;
        if (dead.has(h)) continue;
        for (int y : s.col[h / 840][h % 840])
            for (int u : candidates[y])
                if (h != u) forbidden[h].mark(u);
    }
    for (int it = 0; it < max_iter; it++) {
        bool changed = false;
        for (int a : reps) {
            auto &avoid = forbidden[a];
            if (dead.has(a)) continue;
            Bits acc = avoid;
            for (auto &C : candidates) {
                Bits b;
                bool seen = false;
                for (int i : C)
                    if (!avoid.has(i) && !dead.has(i)) {
                        if (!seen)
                            b = forbidden[i];
                        else
                            b.intersect(forbidden[i]);
                        seen = true;
                    }
                if (!seen) {
                    for (int u : orbit4[a])
                        dead.mark(u);
                    changed = true;
                    break;
                }
                acc.include(b);
            }
            if (!dead.has(a)) {
                assert(!acc.has(a));
                acc.difference(avoid, [&](int r) {
                    if (dead.has(r)) return;
                    for (int k = 0; k < 24; k++) {
                        int x = orbit4[a][k], y = orbit4[r][k];
                        forbidden[x].mark(y);
                        forbidden[y].mark(x);
                    }
                    changed = true;
                });
            }
        }
        for (auto &f : forbidden)
            f.include(dead);
        for (auto &C : candidates) {
            if (none_of(C.begin(), C.end(), [&](int h) { return !dead.has(h); })) return 0;
        }
        if (!changed) break;
    }
    int nn = 0;
    for (int h = 0; h < size_all; h++)
        if (!dead.has(h)) nn++;
    return nn;
}

template <int p> struct Search {
    static constexpr int d = 840 / p;
    using Column = array<uint16_t, p>;
    Column col[4][840];
    uint8_t cuts[840]{};

    int x, w;
    uint64_t nodes = 0;
    int depth = 0;

    void prepare(const string &g, const string &a, const string &b, int i, int j) {
        assert(product(b, power(g, p)) == last);
        x = i * d;
        w = j * d;
        int u = support(conjugate(power(g, i), a));
        int v = support(conjugate(power(g, j), product(inverse(a), b)));
        for (int r = 0; r < 840; ++r)
            cuts[r] = (rear[6 * r] == u) + 2 * (rear[6 * r] == v);

        // Mask bit 1 is set for column k >= t mod d. Bit 2 is set
        // for k >= u mod d. Together they determine all p relabellings.
        for (int mask = 0; mask < 4; ++mask) {
            int n = i + !(mask & 1), m = j + !(mask & 2);
            if (n > m) {
                for (auto &c : col[mask])
                    c.fill(840);
                continue;
            }
            for (int l = 0; l < p; ++l) {
                string h = product(l < n ? rounds : l < m ? a : b, power(g, l));
                for (int r = 0; r < 840; ++r)
                    col[mask][r][l] = index_of.at(product(h, row[6 * r])) / 6;
            }
            for (auto &c : col[mask]) {
                sort(c.begin(), c.end());
                if (adjacent_find(c.begin(), c.end()) != c.end()) c.fill(840);
            }
        }
    }

    // Enumerate the allowed pairs of alteration times in copies i,j.
    // Among the residues modulo d, the first may be the second in time.
    // A tie uses which=1 and both bits are set at the same column.
    int first = 0, latest = -1;
    int deadline[d]{};
    bool permitted[d][d]{};
    bool times(const string &g, int which) {
        first = which;
        int h = 1;
        while (power(g, h) != rounds)
            ++h;
        for (int t = 0; t < d; t++)
            deadline[t] = -1;
        for (int a = 0; a < d; a++)
            for (int b = 0; b < d; b++) {
                int u = x + a, v = w + b, end = 840 - v;
                if (u <= 0 || u > v - u || v - u > end || end > h * d) continue;
                if (h == p && 2 * (end / d) > p) continue;
                if ((a <= b) != (which == 1)) continue;
                int lo = min(a, b), hi = max(a, b);
                permitted[lo][hi] = true;
                latest = max(latest, lo);
                deadline[lo] = max(deadline[lo], hi);
            }
        return latest >= 0;
    }

    // Enumerate short possibilities for the end of the unaltered word.
    // The reverse mask says which alterations have already taken effect.
    struct Trace {
        int r, mask;
        Bits used;
    };
    uint64_t allow[size_all]{};
    int width = 0;
    void backward(int root) {
        vector<Trace> q;
        Trace start = {root, 3, {}};
        q.push_back(start);
        width = 0;
        for (int n = 0; n < 14; ++n) {
            vector<Trace> qq;
            qq.reserve(100);
            for (const auto &item : q)
                for (int r : prev_row[item.r]) {
                    int y = item.mask * 840 + r / 6;
                    if (forbidden[y].has(y) || item.used.has(y)) continue;
                    auto child = item;
                    child.r = r;
                    child.used.include(forbidden[y]);
                    child.used.mark(y);
                    int options = item.mask & cuts[r / 6];
                    for (int sub = options;; sub = (sub - 1) & options) {
                        child.mask = item.mask ^ sub;
                        if (child.mask != 3 - first) qq.push_back(child);
                        if (!sub) break;
                    }
                }
            if (qq.size() > 64) break;
            q.swap(qq);
            ++width;
        }
        for (int c = 0; c < size_all; c++) {
            uint64_t available = 0;
            for (int n = 0; n < int(q.size()); n++) {
                if (!q[n].used.has(c) && ((c / 840) & ~q[n].mask) == 0) available |= 1ULL << n;
            }
            allow[c] = available;
        }
    }
    Bits exclude[d + 1]{};

    // v records the cuts taken just before this column. viable has a
    // bit per ending that has not yet conflicted with a chosen column.
    // We only need to show the two searches cannot even meet.
    bool visit(int k, int r, int mask, int cut, uint64_t viable) {
        int s = r / 6, options = cuts[s] & ~mask;
        for (int v = options;; v = (v - 1) & options) {
            int f = mask | v, y = f * 840 + s;
            uint64_t live = viable & allow[y];
            if (live && !exclude[k].has(y)) {
                int t = mask == 0 ? k : cut;
                bool ok = f == 0       ? k < latest
                          : f == first ? k < deadline[t]
                                       : f == 3 && (!v || permitted[t][k]);
                if (ok) {
                    ++nodes;
                    depth = max(depth, k + 1);
                    if (k + 1 == d - width) return true;
                    exclude[k + 1] = exclude[k];
                    exclude[k + 1].include(forbidden[y]);
                    exclude[k + 1].mark(y);
                    for (int z : next_row[r])
                        if (visit(k + 1, z, f, t, live)) return true;
                }
            }
            if (!v) break;
        }
        return false;
    }
};

template <int p> void check() {
    string g, a, b;
    int id, i, j, which, lo, hi;
    while (cin >> id >> g >> a >> b >> i >> j >> which >> lo >> hi) {
        assert(0 <= lo && lo < hi && hi <= 144);
        Search<p> s;
        s.prepare(g, a, b, i, j);
        if (!s.times(g, which)) throw logic_error("impossible residue order");
        int size = set_conflicts(s, which);
        if (size) {
            for (int y = 0; y < size_all; y++)
                if (forbidden[y].has(y)) s.exclude[0].mark(y);
            for (int index = lo; index < hi; index++) {
                int r = initial[index];
                s.backward(index_of.at(product(g, row[r])));
                assert(0 <= s.width && s.width <= 14);
                if (s.visit(0, r, 0, -1, ~uint64_t(0))) {
                    cerr << "Undecided " << id << " " << row[r] << " " << s.depth << " "
                         << s.width << endl;
                    exit(2);
                }
            }
        }
        cout << id << " " << g << " " << a << " " << b << " " << i << " " << j << " " << which
             << " " << lo << " " << hi << " " << size << " " << s.nodes << " " << s.depth
             << endl;
    }
    if (!cin.eof()) exit(1);
}

int main(int argc, char **argv) {
    init();
    make_orbits();
    if (argc != 2) return 1;
    if (stoi(argv[1]) == 5)
        check<5>();
    else if (stoi(argv[1]) == 7)
        check<7>();
    else
        return 1;
}
