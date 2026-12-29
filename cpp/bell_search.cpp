// Complete a prescribed pattern on joints containing a distinguished bell.
// See bell-section.md. The input is made by bell_section.py.
// Each binary rule forbids one rectangle in a product of two domains.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Keep assertions enabled
#endif

namespace {
using namespace std;
using Mask = unsigned;
using Flags = unsigned __int128;
constexpr int front = 30, cross_end = 110, joints = 350, limit = 710;
constexpr int max_options = 24, max_rules = 96;
constexpr int stack_size = 20000;
struct Cut { int cell; Mask remove; };

int first(Flags f) {
    uint64_t lo = f;
    return lo ? countr_zero(lo) : 64 + countr_zero(uint64_t(f >> 64));
}

// Flag k is active when all remaining options trigger cut k.
struct Links {
    Mask all;
    Flags triggers[max_options]{};
    Cut send[max_rules];
    int n = 0;
    void add(Mask subset, int other, Mask forbidden) {
        assert(n < max_rules && subset && !(subset & ~all));
        for (Mask m = subset; m; m &= m-1)
            triggers[countr_zero(m)] |= Flags(1) << n;
        send[n++] = {other, forbidden};
    }
    Flags active(Mask v) const {
        assert(v != 0 && !(v & ~all));
        Flags a = triggers[countr_zero(v)];
        for (Mask m = v & (v-1); m && a; m &= m-1)
            a &= triggers[countr_zero(m)];
        return a;
    }
};

Links links[limit];
int score[limit][max_options+1];
Flags small[joints][64];
uint16_t joint_flags[1<<17];
int8_t joint_count[1<<17];
vector<string> references;
uint64_t nodes, known, completed;
int efforts, split = -1;
double factor;

Flags active(int i, Mask x) {
    if (i >= joints) return joint_flags[x];
    if (links[i].all < 64) return small[i][x];
    return links[i].active(x);
}

void init() {
    int weights[4];
    cin >> efforts >> factor;
    for (int& w : weights) cin >> w;
    assert(cin && efforts > 0 && factor > 0);
    for (int i = 0; i < limit; ++i) {
        int n;
        cin >> n;
        assert(cin && 0 < n && n <= max_options);
        if (i >= joints) assert(n == 17);
        links[i].all = (1u << n)-1;
        int w = weights[i < front ? 0 : i < cross_end ? 1 : i < joints ? 2 : 3];
        for (int m = 1; m <= n; ++m)
            score[i][m] = int(round(10*w*log2(double(n)/m)));
    }
    int count;
    cin >> count;
    assert(cin && count > 0 && 2*count+1 <= stack_size);
    for (int k = 0; k < count; ++k) {
        int i, j;
        Mask a, b;
        cin >> i >> a >> j >> b;
        assert(cin && 0 <= i && i < j && j < limit);
        links[i].add(a, j, b);
        links[j].add(b, i, a);
    }
    int sizes[17];
    for (int& n : sizes) { cin >> n; assert(0 <= n && n <= 3); }
    int n;
    cin >> n;
    assert(cin && n >= 0);
    references.resize(n);
    for (auto& w : references) {
        cin >> w;
        assert(cin && w.size() == limit-joints && w.find_first_not_of("0123") == string::npos);
    }
    // Each of the last 360 cells has exactly the same list of
    // implications as a function of its 17-bit state. Only destinations vary.
    for (int i = 0; i < limit; ++i) {
        const Links& a = links[i];
        if (i >= joints) {
            assert(a.n == 12);
            for (int j = 0; j < 17; ++j) assert(a.triggers[j] == links[joints].triggers[j]);
        } else if (a.all < 64) {
            for (Mask m = 1; m <= a.all; ++m) small[i][m] = a.active(m);
        }
    }
    for (Mask m = 1; m < 1u << 17; ++m) {
        joint_flags[m] = links[joints].active(m);
        int k = sizes[countr_zero(m)];
        joint_count[m] = (has_single_bit(m) || joint_count[m & (m-1)] == k) ? k : -1;
    }
}

struct State {
    Mask v[limit];
    Cut trail[stack_size];
    int n = 0, progress = 0;
    void reset() {
        for (int i = 0; i < limit; ++i) v[i] = links[i].all;
    }
    // A cut is sent at most once per rule and direction along a path.
    bool push(int i = -1, Mask mask = 0) {
        Cut todo[stack_size];
        int jobs = 0;
        if (i < 0) {
            for (int j = 0; j < limit; ++j)
                for (Flags f = active(j, v[j]); f; f &= f-1)
                    todo[jobs++] = links[j].send[first(f)];
        } else {
            todo[jobs++] = {i, mask};
        }
        while (jobs) {
            auto [a, b] = todo[--jobs];
            Mask x = v[a], y = x & ~b;
            if (x == y) continue;
            if (!y) return false;
            trail[n++] = {a, x};
            v[a] = y;
            progress += score[a][popcount(y)] - score[a][popcount(x)];
            Flags fresh = active(a, y) & ~active(a, x);
            for (; fresh; fresh &= fresh-1) todo[jobs++] = links[a].send[first(fresh)];
        }
        return true;
    }
    void undo(int old, int value) {
        while (n > old) {
            auto [i, previous] = trail[--n];
            v[i] = previous;
        }
        progress = value;
    }
    bool redundant(int i) const {
        Flags m = 0;
        for (Mask y = v[i]; y; y &= y-1) m |= links[i].triggers[countr_zero(y)];
        for (; m; m &= m-1) {
            auto [a, b] = links[i].send[first(m)];
            if (b & v[a]) return false;
        }
        return true;
    }
    bool recognized() const {
        if (references.empty()) return false;
        for (int i = joints; i < limit; ++i)
            if (joint_count[v[i]] < 0) return false;
        for (const auto& r : references) {
            int t = joints;
            while (t < limit && joint_count[v[t]] == r[t-joints]-'0') ++t;
            if (t == limit) return true;
        }
        return false;
    }
} state;

struct Branch {
    int i, n;
    Mask option[max_options];
    int gain[max_options];
};

// Heuristics affect the order of tests and splits only.
int priority(int i, Mask val) {
    auto& l = links[i];
    int s = 0;
    if (i < cross_end) {
        for (Mask r = val; r; r &= r-1) {
            Flags m = l.triggers[countr_zero(r)];
            for (; m; m &= m-1) {
                auto [a,b] = l.send[first(m)];
                s += 100*popcount(b & state.v[a]) / popcount(state.v[a]);
            }
        }
        return s/popcount(val) + (popcount(val)==2 ? 80 : 0) + (i < front ? 0 : 75);
    }
    for (int j = 0; j < l.n; ++j) {
        auto [a,b] = l.send[j];
        int n = popcount(state.v[a]);
        if (n > 1) s += (100*popcount(state.v[a] & b)/n)*(n <= 5 ? 2 : 1);
    }
    return s/3 + (popcount(val) == 2 ? 80 : 0);
}

int candidates(int *order) {
    int m = 0, rank[joints], least = max_options+1;
    for (int i = 0; i < joints; ++i) {
        Mask v = state.v[i];
        if (has_single_bit(v) || (i < front && state.redundant(i))) continue;
        least = min(least, popcount(v));
        if (popcount(v) <= 3) {
            rank[i] = priority(i,v);
            order[m++] = i;
        }
    }
    if (!m && least <= max_options) {
        for (int i = 0; i < joints; ++i) {
            if (popcount(state.v[i]) == least && !state.redundant(i)) {
                rank[i] = priority(i,state.v[i]);
                order[m++] = i;
            }
        }
    }
    if (m > efforts)
        nth_element(order, order+efforts, order+m, [&](int a, int b){return rank[a] > rank[b];});
    return min(m,efforts);
}

// Test every remaining value of each trial variable. Delete failed
// trials, also imposing any deletions common to all trials.
int probe(Branch& best) {
    int order[joints], touched[limit];
    Mask common[limit]{};
    for (;;) {
        if (state.recognized()) { ++known; return -1; }
        int count = candidates(order);
        if (!count) return -2;
        bool changed = false;
        double high = -1e100;
        for (int z = 0; z < count; ++z) {
            int i = order[z], old = state.n, start = state.progress;
            if (has_single_bit(state.v[i])) continue;
            int len = 0;
            Mask failed = 0;
            Branch trial;
            trial.i = i;
            trial.n = 0;
            for (Mask y = state.v[i]; y; y &= y-1) {
                Mask bit = y & -y;
                if (!state.push(i, state.v[i] ^ bit)) {
                    failed = bit;
                    state.undo(old, start);
                    break;
                }
                if (!trial.n) {
                    for (int a = old; a < state.n; ++a) {
                        auto [j,w] = state.trail[a];
                        if (!common[j]) touched[len++] = j;
                        common[j] |= w ^ state.v[j];
                    }
                } else {
                    int k = 0;
                    for (int a = 0; a < len; ++a) {
                        int j = touched[a];
                        common[j] &= ~state.v[j];
                        if (common[j]) touched[k++] = j;
                    }
                    len = k;
                }
                trial.option[trial.n] = bit;
                trial.gain[trial.n++] = state.progress - start;
                state.undo(old, start);
            }
            if (failed) {
                for (int a = 0; a < len; ++a) common[touched[a]] = 0;
                if (!state.push(i,failed)) return -1;
                changed = true;
            } else if (len) {
                for (int a = 0; a < len; ++a) {
                    int j = touched[a];
                    if (!state.push(j,common[j])) return -1;
                    common[j] = 0;
                }
                changed = true;
            } else if (!changed) {
                double value = 0;
                for (int t = 0; t < trial.n; ++t) value -= exp(-factor*trial.gain[t]);
                if (value > high) { high = value; best = trial; }
            }
        }
        if (!changed) { assert(high > -1e80); return 1; }
    }
}

vector<pair<int,Mask>> path;
uint64_t tasks = 0;
void solve(int depth = 0) {
    ++nodes;
    if (depth == split) {
        ++tasks;
        cout << "branch " << path.size();
        for (auto [i,m] : path) cout << " " << i << " " << m;
        cout << "\n";
        return;
    }
    Branch b;
    int status = probe(b);
    if (status == -1) return;
    if (status == -2) {
        ++completed;
        cout << "witness";
        for (int i = 0; i < limit; ++i) {
            assert(has_single_bit(state.v[i]) || (i < front && state.redundant(i)));
            cout << " " << countr_zero(state.v[i]);
        }
        cout << endl;
        return;
    }
    int old = state.n, start = state.progress;
    for (int j = 0; j < b.n; ++j) {
        Mask keep = b.option[j];
        bool ok = state.push(b.i,~keep);
        assert(ok);
        path.emplace_back(b.i,keep);
        solve(depth+1);
        path.pop_back();
        state.undo(old,start);
    }
}

// Assign the requested front cells before any heuristic splitting.
// Report the resulting domains for the front and the crossing slots.
void project(Mask indices) {
    int best = 25, pick = -1;
    for (Mask m = indices; m; m &= m-1) {
        int i = countr_zero(m), k = popcount(state.v[i]);
        if (k > 1 && k < best) best = k, pick = i;
    }
    if (pick < 0) {
        ++tasks;
        for (int i = 0; i < cross_end; ++i) cout << state.v[i] << (i+1 == cross_end ? '\n' : ' ');
        return;
    }
    int old = state.n, start = state.progress;
    for (Mask m = state.v[pick]; m; m &= m-1) {
        if (state.push(pick,~(m&-m))) project(indices);
        state.undo(old,start);
    }
}

} // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    init();
    state.reset();
    if (argc == 3 && string(argv[1]) == "--project") {
        Mask indices = stoul(argv[2]);
        assert(indices && (indices >> front) == 0);
        if (state.push()) project(indices);
    } else {
        assert(argc == 1 || (argc == 3 && string(argv[1]) == "--split"));
        if (argc == 3) split = stoi(argv[2]);
        int k;
        bool live = state.push();
        while (cin >> k) {
            int n = state.n, score0 = state.progress;
            bool ok = live;
            for (int j = 0; j < k; ++j) {
                int i;
                Mask keep;
                cin >> i >> keep;
                assert(cin && i >= 0 && i < joints && keep);
                if (ok) ok = state.push(i,~keep);
            }
            if (ok) solve();
            state.undo(n,score0);
        }
        assert(cin.eof());
    }
    cerr << nodes << ' ' << known << ' ' << completed << ' ' << tasks << '\n';
}
