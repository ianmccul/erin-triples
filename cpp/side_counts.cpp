// Which joint counts are forced by a set of rows? See side_counts.py.
// A 64-bit mask stores a domain of six-bit patterns at a joint, or of
// three-bit patterns at a suffix. Each start bit has three occurrences.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;
using Mask = uint64_t;

constexpr int N = 840;
int rows[2*N][6];
vector<pair<int,int>> where[3*N];
Mask legal, balanced[64], bit_set[6], count_set[4];
struct Class {
    int position[N], start[N];
    bool given = false;
} classes[1024];

int degree(int j) { return j < N ? 6 : 3; }
int number(int word) { return popcount(unsigned(word & 7)); }
Mask bit(int i) { return Mask(1) << i; }

void read_input() {
    cin >> legal;
    assert(popcount(legal) == 17);
    for (int w = 0; w < 64; ++w) {
        count_set[number(w)] |= bit(w);
        for (int i = 0; i < 6; ++i)
            if ((w >> i) & 1) bit_set[i] |= bit(w);
        if (!(legal & bit(w))) continue;
        for (int m = 0; m < 64; ++m)
            if (number(w & m) == number((w & m) >> 3))
                balanced[m] |= bit(w);
    }
    for (int j = 0; j < 2*N; ++j)
        for (int i = 0; i < degree(j); ++i) {
            int r;
            if (j < N) cin >> r;
            else r = 3*(j-N)+i;
            assert(cin && 0 <= r && r < 3*N);
            rows[j][i] = r;
            where[r].emplace_back(j, i);
        }
    for (auto &entry : where) assert(entry.size() == 3);
    int n;
    cin >> n;
    for (int i = 0; i < n; ++i) {
        int m;
        cin >> m;
        assert(cin && 0 <= m && m < 1024 && !classes[m].given);
        auto &c = classes[m];
        c.given = true;
        for (int &p : c.position) {
            cin >> p;
            assert(0 <= p && p < 60);
        }
        for (int s = 0; s < N; ++s) {
            cin >> c.start[s];
            assert(cin && c.start[s]/3 == s);
        }
    }
}

// Each forced bit can put at most three further constraints on the queue.
struct Queue {
    int q[2*N+9*N], l = 0, r = 0;
    void push(int j) {
        assert(r < 11*N);
        q[r++] = j;
    }
};

struct State {
    Mask domain[2*N];
    bool fixed[3*N] = {};
    bool propagate(Queue &todo) {
        while (todo.l < todo.r) {
            int j = todo.q[todo.l++];
            for (int i = 0; i < degree(j); ++i) {
                int r = rows[j][i];
                if (fixed[r]) continue;
                Mask on = domain[j] & bit_set[i];
                if (on && on != domain[j]) continue;
                fixed[r] = true;
                for (auto [k,h] : where[r]) {
                    Mask after = domain[k] & (on ? bit_set[h] : ~bit_set[h]);
                    if (after == domain[k]) continue;
                    if (!after) return false;
                    domain[k] = after;
                    todo.push(k);
                }
            }
        }
        return true;
    }

    bool try_at(int j, Mask choice) {
        Queue todo;
        domain[j] = choice;
        todo.push(j);
        return propagate(todo);
    }

    int unsettled() const {
        int n = 0;
        for (int j = 0; j < N; ++j) {
            assert(domain[j]);
            int first = countr_zero(domain[j]);
            n += (domain[j] & ~count_set[number(first)]) != 0;
        }
        return n;
    }

    // Try each remaining rotation separately. Drop it only if it gives a
    // contradiction, then propagate the smaller domain in the real state.
    void prune() {
        bool again;
        do {
            again = false;
            for (int j = N; j < 2*N; ++j) {
                if (has_single_bit(domain[j])) continue;
                Mask good = 0;
                for (Mask a = domain[j]; a; a &= a-1) {
                    State copy = *this;
                    Mask choice = a & -a;
                    if (copy.try_at(j, choice)) good |= choice;
                }
                assert(good);
                if (good == domain[j]) continue;
                bool ok = try_at(j, good);
                assert(ok);
                again = true;
            }
        } while (again && unsettled());
    }
};

// Mode 0 takes the small side, mode 1 the large side. Mode 2 uses
// both with a separate balance condition at every joint.
void test(int index, const Class &c, Mask small, int mode) {
    State z;
    Queue todo;
    bool used[N];
    for (int s = 0; s < N; ++s)
        used[s] = ((small >> c.position[s]) & 1) ^ (mode == 1);
    for (int j = 0; j < N; ++j) {
        z.domain[j] = legal;
        if (mode == 2) {
            int m = 0;
            for (int i = 0; i < 6; ++i)
                if (used[rows[j][i]/3]) m |= 1 << i;
            z.domain[j] = balanced[m];
            todo.push(j);
        }
    }
    for (int s = 0; s < N; ++s) {
        z.domain[N+s] = (mode == 2 || used[s]) ? bit(1)|bit(2)|bit(4) : bit(0);
        todo.push(N+s);
    }
    bool ok = z.propagate(todo);
    assert(ok);
    int first = z.unsettled();
    if (first) z.prune();
    int last = z.unsettled();
    // The particular pair in the input must still be possible.
    for (int j = 0; j < N; ++j) {
        int w = 0;
        for (int i = 0; i < 6; ++i) {
            int r = rows[j][i], s = r/3;
            if ((mode == 2 || used[s]) && c.start[s] == r) w |= 1 << i;
        }
        assert(z.domain[j] & bit(w));
    }
    cout << index << ' ' << mode << ' ' << first << ' ' << last << '\n';
}

int main() {
#ifdef NDEBUG
#error Compile with assertions enabled
#endif
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_input();
    int n;
    cin >> n;
    for (int j = 0; j < n; ++j) {
        int index, m, k;
        Mask small;
        cin >> index >> m >> small >> k;
        assert(cin && index == j && 0 <= m && m < 1024 && classes[m].given);
        const auto &c = classes[m];
        int a = 0;
        for (int p : c.position) a += (small >> p) & 1;
        assert(min(a, N-a) == k);
        if (a > N/2) small = ~small;
        for (int mode = 0; mode < 3; ++mode) test(index, c, small, mode);
    }
}
