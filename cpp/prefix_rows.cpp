// Enumerate pre-call row sets for a prescribed opening of a 5,002.
// See prefix_rows.py for the input and an independent check on the answers.
// There is no restriction on the first-four counts. Separate circuits
// are allowed here. The Python program checks the calls and connectivity.
// Compile as C++20 with assertions enabled. One thread per process.
#ifdef NDEBUG
#error Need assertions
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
namespace {
constexpr int N = 2520, L = 840, C = 1680, DUMMY = N;
using Bits = uint32_t;
int nextrow[N][2], label[N];
string name[N];
map<string, int> rows, labels;
int Z, R;
int group[C][6], sizeAt[C], nct[N + 1];
struct At {
    int16_t g, j;
};
At reverseIndex[N + 1][3];
void setup() {
    string t = "1234567";
    do {
        bool even = true;
        for (int i = 0; i < 7; ++i)
            for (int j = 0; j < i; ++j)
                even ^= t[i] < t[j];
        if (even) {
            int j = rows.size();
            assert(j < N);
            rows[t] = j;
            name[j] = t;
            label[j] = labels.emplace(t.substr(3), labels.size()).first->second;
        }
    } while (next_permutation(t.begin(), t.end()));
    assert(rows.size() == N && labels.size() == L);
    R = rows.at("1234567");
    Z = rows.at("3124567");
    for (int i = 0; i < N; ++i) {
        for (int b = 0; b < 2; ++b) {
            string u = name[i];
            for (int a : {b ? 5 : 7, 3, 1, 3, 1, 3}) {
                for (int j = 0; j < 7;) {
                    if (++j == a)
                        continue;
                    swap(u[j - 1], u[j]);
                    ++j;
                }
            }
            nextrow[i][b] = rows.at(u);
        }
    }
}
struct Problem {
    int given[N + 1];
    int nf;
    bool hole[L]{};
    void build(string w, string omissions[6]) {
        bool usedOut[N]{}, usedIn[N]{};
        int r = R;
        nf = 0;
        vector<int> left[L], right[L];
        // A left row abcdefg can lead to bdafcge or bdaecfg.
        // Group the left rows by bdac and the right by places 1,2,3,5.
        for (int i = 0; i < N; ++i) {
            string s = name[i];
            auto a = labels.at(string({s[1], s[3], s[0], s[2]}));
            auto b = labels.at(string({s[0], s[1], s[2], s[4]}));
            left[a].push_back(i);
            right[b].push_back(i);
        }
        for (int i = 0; i < 6; ++i)
            hole[labels.at(omissions[i])] = true;
        for (auto c : w) {
            assert(c == 'P' || c == 'B');
            assert(!usedOut[r]);
            given[nf++] = r;
            usedOut[r] = true;
            r = nextrow[r][c == 'B'];
            assert(!usedIn[r]);
            usedIn[r] = true;
        }
        if (r == Z)
            r = R;
        given[nf++] = r;
        fill_n(nct, N + 1, 0);
        fill_n(sizeAt, C, 0);
        for (int i = 0; i < N; ++i)
            group[label[i]][sizeAt[label[i]]++] = i;
        for (int j = 0; j < L; ++j) {
            int k = L + j;
            assert(left[j].size() == 3 && right[j].size() == 3);
            for (int a = 0; a < 3; ++a) {
                int v = left[j][a], t = -1;
                for (int z : right[j])
                    if (nextrow[v][0] != z && nextrow[v][1] != z) {
                        assert(t == -1);
                        t = z;
                    }
                assert(t != -1);
                // Align each source with the one target it cannot reach.
                // Remove already fixed arrows at both ends of this matching.
                // For the short group the entrance is at Z and the exit at R.
                group[k][a] = usedOut[v] ? DUMMY : v;
                group[k][a + 3] = (usedIn[t] || t == R) ? DUMMY : (t == Z ? R : t);
            }
            sizeAt[k] = 6;
        }
        for (int g = 0; g < C; ++g) {
            if (g < L && hole[g])
                continue;
            const int n = sizeAt[g];
            for (int j = 0; j < n; ++j) {
                int v = group[g][j];
                if (v == DUMMY)
                    continue;
                assert(nct[v] < 3);
                reverseIndex[v][nct[v]++] = {int16_t(g), int16_t(j)};
            }
        }
    }
};
Bits root[2], need[2][6][2];
// Each present label requires exactly one of its three rows. At a
// joint of three sources and three destinations, the selected masks
// can be matched if their sizes agree and the only selected pair,
// if a singleton, is not a forbidden diagonal. There are 17 masks.
void make_patterns() {
    for (int kind = 0; kind < 2; ++kind) {
        int n = kind ? 6 : 3, i = 0;
        for (int k = 0; k < (1 << n); ++k) {
            auto a = k & 7, b = k >> 3;
            if (kind == 0 ? popcount(unsigned(a)) != 1
                          : popcount(unsigned(a)) != popcount(unsigned(b)) ||
                                (a == b && popcount(unsigned(a)) == 1))
                continue;
            for (int j = 0; j < n; ++j)
                need[kind][j][k >> j & 1] |= Bits(1) << i;
            ++i;
        }
        assert(i == (kind ? 17 : 3));
        root[kind] = (1u << i) - 1;
    }
}
long long nodes, probes;
// One support mask for each of the two table types. Index 0 fails.
struct Update {
    uint16_t state;
    uint8_t forced, yes;
};
// Build all reachable sets of surviving patterns by intersecting with
// single Boolean observations. Each transition also tells us which
// other coordinates become compulsory for the first time.
struct Automaton {
    vector<array<Update, 12>> table;
    vector<Update> status;
    map<Bits, int> index[2];
    int start[2];
    void setup() {
        table.resize(1);
        status.resize(1);
        for (int k : {0, 1}) {
            const int n = k ? 6 : 3;
            vector<Bits> masks;
            auto state = [&](Bits m) {
                if (!m)
                    return 0;
                if (index[k].count(m))
                    return index[k].at(m);
                int i = table.size();
                index[k][m] = i;
                masks.push_back(m);
                table.emplace_back();
                Update v = {uint16_t(i), 0, 0};
                for (int j = 0; j < n; ++j) {
                    Bits z = m & need[k][j][1];
                    if (!z || z == m)
                        v.forced |= 1 << j;
                    if (z == m)
                        v.yes |= 1 << j;
                }
                status.push_back(v);
                return i;
            };
            start[k] = state(root[k]);
            for (size_t a = 0; a < masks.size(); ++a) {
                Bits m = masks[a];
                int i = state(m);
                for (int j = 0; j < n; ++j)
                    for (int b : {0, 1}) {
                        int t = state(m & need[k][j][b]);
                        auto v = status[t];
                        v.forced &= ~status[i].forced & ~(1 << j);
                        table[i][j * 2 + b] = v;
                    }
            }
        }
        assert(table.size() < 1024);
    }
} aut;
struct Trail {
    int q[N];
    int qsize;
    struct Save {
        uint16_t g, x;
    } change[3 * N];
    int csize;
};
Trail trail;
// Propagate new facts on a queue. Each pre-call row occurs in at most
// three constraints. Trial assignments are undone in reverse order.
struct State {
    uint16_t pos[C];
    int8_t val[N];
    int left;
    bool add(int v, bool b) {
        trail.csize = trail.qsize = 0;
        if (v == DUMMY)
            return !b;
        if (val[v])
            return val[v] == (b ? 1 : -1);
        val[v] = b ? 1 : -1;
        --left;
        trail.q[trail.qsize++] = v;
        for (int i = 0; i < trail.qsize; ++i) {
            int x = trail.q[i];
            for (int l = 0; l < nct[x]; ++l) {
                auto [g, j] = reverseIndex[x][l];
                auto z = aut.table[pos[g]][2 * j + (val[x] > 0)];
                if (!z.state)
                    return false;
                if (pos[g] == z.state)
                    continue;
                trail.change[trail.csize++] = {uint16_t(g), pos[g]};
                pos[g] = z.state;
                for (unsigned u = z.forced; u; u &= u - 1) {
                    int h = countr_zero(u);
                    int y = group[g][h];
                    assert(y < N);
                    if (val[y])
                        continue;
                    val[y] = (z.yes >> h & 1) ? 1 : -1;
                    --left;
                    trail.q[trail.qsize++] = y;
                }
            }
        }
        return true;
    }
    void undo() {
        left += trail.qsize;
        for (int i = 0; i < trail.qsize; ++i)
            val[trail.q[i]] = 0;
        for (int i = trail.csize - 1; i >= 0; --i) {
            auto [g, z] = trail.change[i];
            pos[g] = z;
        }
    }
    bool seed(Problem &p) {
        left = N;
        fill_n(val, N, 0);
        for (int g = 0; g < C; ++g) {
            pos[g] = g < L && p.hole[g] ? 0 : aut.start[g >= L];
            for (int j = 0; j < sizeAt[g]; ++j)
                if (group[g][j] == DUMMY) {
                    pos[g] = aut.table[pos[g]][2 * j].state;
                    if (!pos[g])
                        return false;
                }
        }
        for (int i = 0; i < L; ++i)
            if (p.hole[i])
                for (int j = 0; j < 3; ++j) {
                    int x = group[i][j];
                    if (!add(x, false))
                        return false;
                }
        for (int g = L; g < C; ++g) {
            for (int j = 0; j < 6; ++j) {
                int x = group[g][j];
                if (x == DUMMY)
                    continue;
                auto z = aut.status[pos[g]];
                if ((z.forced >> j & 1) && !add(x, z.yes >> j & 1))
                    return false;
            }
        }
        for (int j = 0; j < p.nf; ++j)
            if (!add(p.given[j], true))
                return false;
        return true;
    }
};
int branch;
int trial(State &s, int x, bool t) {
    ++probes;
    bool ok = s.add(x, t);
    int n = trail.qsize;
    s.undo();
    return ok ? n : -1;
}
// Probe either value. If one fails the other is forced. The trial
// budget affects only which row to branch on, never the set of answers.
int choose(State &s) {
    int best = -1;
    long long prio = -1;
    while (s.left) {
        int before = s.left;
        int count = 0;
        for (int x = 0; x < N; ++x) {
            if (s.val[x])
                continue;
            int a = trial(s, x, true), b = trial(s, x, false);
            if (a == -1 || b == -1) {
                if (a == b || !s.add(x, a != -1))
                    return -1;
                if (!s.left)
                    return N;
                if (best < 0 || s.val[best]) {
                    best = -1;
                    prio = -1;
                }
                continue;
            }
            long long rate = 1LL * a * b + 20 * min(a, b);
            if (rate > prio) {
                prio = rate;
                best = x;
            }
            if (++count >= branch && best >= 0)
                return best;
        }
        if (before == s.left)
            break;
        best = -1;
        prio = -1;
    }
    if (!s.left)
        return N;
    assert(best >= 0 && !s.val[best]);
    return best;
}
long long hits;
void walk(State &s, int which) {
    ++nodes;
    int x = choose(s);
    if (x < 0)
        return;
    if (x == N) {
        assert(s.left == 0 && count(s.val, s.val + N, 1) == 834);
        assert(s.val[R] == 1 && s.val[Z] == -1);
        ++hits;
        cout << "rows " << which << ' ';
        for (int r = 0; r < N; ++r)
            cout << (s.val[r] == 1);
        cout << '\n';
        return;
    }
    for (int a : {1, 0}) {
        State child = s;
        if (child.add(x, a))
            walk(child, which);
    }
}
} // namespace
#ifndef ERIN_HELD
int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (argc > 3) {
        cerr << "Usage: prefix-rows [omission-list-number or -1] [probe count]\n";
        return 1;
    }
    setup();
    make_patterns();
    aut.setup();
    int which = argc >= 2 ? stoi(argv[1]) : -1;
    branch = argc >= 3 ? stoi(argv[2]) : 1000;
    assert(which >= -1 && which < 184 && branch >= 1);
    string w;
    cin >> w;
    assert(!w.empty() && w.size() <= 834);
    int k = -1;
    string arr[6];
    while (cin >> arr[0]) {
        ++k;
        for (int i = 1; i < 6; ++i) {
            cin >> arr[i];
            assert(cin);
        }
        if (which >= 0 && k != which)
            continue;
        Problem p;
        p.build(w, arr);
        State s;
        hits = nodes = probes = 0;
        if (s.seed(p))
            walk(s, k);
        cout << "done " << k << ' ' << w.size() << ' ' << branch << ' ' << nodes << ' ' << probes
             << ' ' << hits << endl;
    }
    assert(k == 183);
}
#endif
