// Exhaust small changes from a labelled family of Erin starts.
// See near-families.md and near_families.py. Input uses one-based
// signed coordinates and zero-based suffix and start indices.
#ifdef NDEBUG
#error Run this checker with assertions enabled
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
namespace {
constexpr int N = 1024, rows = 2520, suffixes = 840, M = 25;
int idx[rows], rel[rows][suffixes], src[rows], dst[rows];
struct Vec {
    int n, a[9];
    void read() {
        cin >> n;
        assert(n > 0 && n <= 8);
        for (int j = 0; j < n; j++) {
            cin >> a[j];
            assert(abs(a[j]) < N && a[j]);
            for (int k = 0; k < j; k++)
                assert(abs(a[j]) != abs(a[k]));
        }
    }
};
Vec delta[rows], wt[suffixes], q[suffixes];
vector<int> hits[2 * N], share[2 * N], live;
bool blocked[rows], busy[suffixes];
int cur[N], place[N], present[N], chosen[M];
long long mark[2 * N], tick, nodes, out[M], emit[M];
int cap, jid, nz;
vector<vector<int>> holes[3], nulls;
int pos[7], missing, shortrow, keep[184], reverse_pair;
// Add one unit, maintaining a compact list of the nonzero demands.
void add(int x) {
    auto &v = cur[abs(x)];
    int y = abs(x);
    if (!v) {
        place[y] = nz;
        present[nz++] = y;
    } else if ((x < 0 && v == 1) || (x > 0 && v == -1)) {
        int w = present[--nz];
        present[place[y]] = w;
        place[w] = place[y];
    }
    v += x > 0 ? 1 : -1;
}
void adjust(const Vec &v, int d) {
    for (int i = 0; i < v.n; i++)
        add(d * v.a[i]);
}
constexpr int J = suffixes;
int initial[J], group_id[J], inverse[J], suffixbit[J], current[J], difference[J][16];
int in[rows], outgoing[rows], via[rows];
bool valid[64];
unsigned possible[J][64];
vector<int> member[2 * J], use[2 * J];
long long epoch, stamp[2 * J];
int changed[2 * J], room[2 * J];

long long trials = 0;
// For a singleton the source in position i and target in
// position i would be a forbidden pair. Other equal sizes always fit.
void labels() {
    for (int j = 0; j < J; j++) {
        for (int i = 0; i < 6; i++) {
            int r;
            cin >> r;
            assert(r >= 0 && r < rows);
            (i < 3 ? outgoing : in)[r] = 6 * j + i;
        }
    }
    for (int &r : via)
        cin >> r;
    int n = 0;
    for (int y = 0; y < 64; y++) {
        int u = y & 7, v = y >> 3;
        bool ok = __builtin_popcount(u) == __builtin_popcount(v) &&
                  (__builtin_popcount(u) != 1 || u != v);
        n += ok;
        valid[y] = ok;
    }
    assert(n == 17 && cin);
}
void toggle(int *occ, int i) { occ[i / 6] ^= 1 << (i % 6); }
// A group is one joint, or all eight joints of one exchange.
// For a joint mask x precompute the settings of the four switches
// that allow a matching. A bit set in possible[j][x] means success.
void setup() {
    for (auto &v : member)
        v.clear();
    for (auto &v : use)
        v.clear();
    fill_n(current, J, 0);
    fill_n(suffixbit, J, 0);
    fill_n(inverse, J, -1);
    for (auto &l : difference)
        fill_n(l, 16, 0);
    for (int j = 0; j < J; j++) {
        group_id[j] = j;
        int r;
        cin >> r;
        assert(idx[r] == j);
        initial[j] = r;
        toggle(current, in[r]);
        toggle(current, outgoing[r]);
    }
    int n;
    cin >> n;
    for (int p = J; p < J + n; p++) {
        for (int s = 0; s < 4; s++) {
            int b;
            cin >> b;
            int k = idx[b], a = initial[k];
            assert(inverse[k] == -1);
            inverse[k] = p;
            for (int m = 0; m < 16; m++)
                if (m >> s & 1)
                    suffixbit[k] |= 1 << m;
            for (int t : {in[a], in[b], outgoing[a], outgoing[b]}) {
                int j = t / 6;
                assert(group_id[j] == j || group_id[j] == p);
                group_id[j] = p;
                for (int m = 0; m < 16; m++)
                    if (m >> s & 1)
                        difference[j][m] ^= 1 << (t % 6);
            }
        }
    }
    for (int j = 0; j < J; ++j) {
        int p = group_id[j];
        member[p].push_back(j);
        assert(valid[current[j]]);
        for (int x = 0; x < 64; ++x) {
            unsigned z = 0;
            for (int m = 0; m < 16; m++)
                if (valid[x ^ difference[j][m]])
                    z |= 1u << m;
            possible[j][x] = z;
        }
    }
    for (int g = J; g < J + n; ++g)
        assert(member[g].size() == 8);
    assert(cin);
}
void build_support() {
    for (int j = 0; j < (int)nulls.size(); j++) {
        for (int r : nulls[j]) {
            int orig = initial[idx[r]];
            for (int t : {in[orig], in[r], outgoing[orig], outgoing[r]}) {
                auto &list = use[group_id[t / 6]];
                if (list.empty() || list.back() != j)
                    list.push_back(j);
            }
        }
    }
}
// Install the omissions, the short group and h extra starts.
// At each changed group require at least one simultaneous setting.
// A suffix whose entry was replaced can no longer use its switch.
// Return a failing group or -1, restoring the global state on exit.
int failed(int h) {
    ++trials;
    ++epoch;
    int n = 0;
    auto touch = [&](int i) {
        int p = group_id[i / 6];
        if (stamp[p] != epoch) {
            stamp[p] = epoch;
            changed[n++] = p;
            room[p] = 65535;
        }
        toggle(current, i);
    };
    auto remove_suffix = [&](int k) {
        int r = initial[k];
        touch(in[r]);
        touch(outgoing[r]);
        if (inverse[k] >= 0)
            room[inverse[k]] &= ~suffixbit[k];
    };
    for (int j = 0; j < missing; j++)
        remove_suffix(pos[j]);
    if (shortrow >= 0) {
        remove_suffix(idx[shortrow]);
        touch(in[shortrow]);
        touch(outgoing[via[shortrow]]);
    }
    for (int j = 0; j < h; j++) {
        int r = chosen[j];
        remove_suffix(idx[r]);
        touch(in[r]);
        touch(outgoing[r]);
    }
    int pick = -1;
    for (int i = 0; i < n; i++) {
        int p = changed[i], a = room[p];
        for (int z : member[p])
            a &= possible[z][current[z]];
        if (!a && (pick < 0 || use[p].size() < use[pick].size()))
            pick = p;
    }
    auto restore = [&](int k) {
        toggle(current, in[initial[k]]);
        toggle(current, outgoing[initial[k]]);
    };
    for (int j = 0; j < missing; j++)
        restore(pos[j]);
    if (shortrow >= 0) {
        restore(idx[shortrow]);
        toggle(current, in[shortrow]);
        toggle(current, outgoing[via[shortrow]]);
    }
    for (int j = 0; j < h; j++) {
        int r = chosen[j];
        restore(idx[r]);
        toggle(current, in[r]);
        toggle(current, outgoing[r]);
    }
    return pick;
}
vector<int> all_nulls;
// A solution of the vector equation might still need a further
// zero-sum set for local legality. Such a set must meet any group
// that fails. Once all groups pass, try every remaining extension.
void report(int h) {
    int p = failed(h);
    if (p < 0) {
        ++emit[h];
        {
            cout << jid << ' ' << shortrow << ' ' << missing;
            for (int i = 0; i < missing; i++)
                cout << ' ' << pos[i];
            cout << ' ' << h;
            for (int i = 0; i < h; i++)
                cout << ' ' << chosen[i];
            cout << '\n';
        }
    }
    for (int j : p < 0 ? all_nulls : use[p]) {
        auto &a = nulls[j];
        if (int(a.size()) + h > cap)
            break;
        bool good = true;
        for (int r : a)
            if (busy[idx[r]])
                good = false;
        if (!good)
            continue;
        int n = h;
        for (int r : a) {
            busy[idx[r]] = true;
            chosen[n++] = r;
        }
        report(n);
        for (int r : a)
            busy[idx[r]] = false;
    }
}

// With a nonzero demand, some row must contribute the indicated
// sign at the chosen coordinate. Branch on the first such row.
// During the initial run (empty=true), collect zero sums for use
// as supplements in all subsequent searches on this family.
template <bool empty> void search(int h) {
    ++nodes;
    if (!nz) {
        ++out[h];
        if (empty) {
            vector<int> ls(chosen, chosen + h);
            sort(ls.begin(), ls.end());
            nulls.push_back(ls);
        } else
            report(h);
        return;
    }
    int rem = cap - h;
    if (!rem || nz > 7 * rem)
        return;
    int pick = -1, best = 10000, pack = 0;
    // Select demand coordinates no single row can meet together.
    // Multiplicities count because the input vectors have entries
    // only 0,+1,-1. This bounds the required number of extra rows.
    ++tick;
    for (int i = 0; i < nz; ++i) {
        int k = present[i], n = cur[k];
        int t = N + (n > 0 ? k : -k);
        int alts = int(hits[t].size());
        if (alts < abs(n))
            return;
        int score = alts - abs(n);
        if (score < best) {
            pick = t;
            best = score;
        }
        if (mark[t] != tick) {
            pack += abs(n);
            if (pack > rem)
                return;
            for (int t0 : share[t])
                mark[t0] = tick;
        }
    }
    assert(pick >= 0);
    assert(hits[pick].size() < 200);
    int list[200], m = 0;
    for (int r : hits[pick])
        if (!blocked[r] && !busy[idx[r]]) {
            list[m++] = r;
            assert(m < 200);
            blocked[r] = true;
            busy[idx[r]] = true;
            chosen[h] = r;
            adjust(delta[r], -1);
            search<empty>(h + 1);
            adjust(delta[r], 1);
            busy[idx[r]] = false;
        }
    for (int j = 0; j < m; j++)
        blocked[list[j]] = false;
}
bool get() {
    cin >> jid;
    assert(cin);
    if (jid < 0)
        return false;
    for (auto &x : hits)
        x.clear();
    for (auto &x : share)
        x.clear();
    live.clear();
    nulls.clear();
    int n;
    cin >> n;
    assert(n > 0 && n <= 1680);
    for (auto &x : q)
        x.read();
    for (auto &x : wt)
        x.read();
    for (int j = 0; j < n; j++) {
        int r;
        cin >> r;
        delta[r].read();
        live.push_back(r);
        for (int u = 0; u < delta[r].n; u++) {
            int t = N + delta[r].a[u];
            hits[t].push_back(r);
            for (int v = 0; v < delta[r].n; v++)
                if (u != v)
                    share[t].push_back(N + delta[r].a[v]);
        }
    }
    for (auto &x : share) {
        sort(x.begin(), x.end());
        x.erase(unique(x.begin(), x.end()), x.end());
    }
    setup();
    assert(cin);
    return true;
}
// Every minimal nonempty zero sum has a least row. The search
// stops at its first zero sum, so larger ones can be handled by
// returning repeatedly to the list of supplements.
void empty_pass() {
    nodes = 0;
    fill(out, out + M, 0);
    for (int r : live) {
        blocked[r] = true;
        busy[idx[r]] = true;
        chosen[0] = r;
        adjust(delta[r], -1);
        search<true>(1);
        adjust(delta[r], 1);
        busy[idx[r]] = false;
        assert(!nz);
    }
    for (int r : live)
        blocked[r] = false;
    sort(nulls.begin(), nulls.end(),
         [](auto &u, auto &v) { return u.size() != v.size() ? u.size() < v.size() : u < v; });
    nulls.erase(unique(nulls.begin(), nulls.end()), nulls.end());
}
void walk(int m, int r) {
    shortrow = r;
    missing = m == 0 ? 5 : 6;
    if (r >= 0) {
        busy[idx[r]] = true;
        adjust(wt[idx[r]], 1);
        adjust(q[src[r]], -1);
        adjust(q[dst[r]], 1);
    }
    int index = -1;
    for (auto &x : holes[m]) {
        ++index;
        if (m == 2 && reverse_pair && !keep[index])
            continue;
        int k = 0;
        for (int y : x) {
            int s = r < 0 ? y : rel[r][y];
            assert(!busy[s]);
            pos[k++] = s;
            busy[s] = true;
            adjust(wt[s], 1);
        }
        search<false>(0);
        for (int i = 0; i < missing; i++) {
            int s = pos[i];
            busy[s] = false;
            adjust(wt[s], -1);
        }
    }
    if (r >= 0) {
        busy[idx[r]] = false;
        adjust(wt[idx[r]], -1);
        adjust(q[src[r]], 1);
        adjust(q[dst[r]], -1);
    }
    assert(!nz);
}
} // namespace
int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 2);
    cap = stoi(argv[1]);
    assert(cap >= 1 && cap <= 24);

    for (int &v : idx)
        cin >> v;
    for (int m = 0; m < 3; m++) {
        int n;
        cin >> n;
        assert(n > 0);
        for (int i = 0; i < n; i++) {
            vector<int> l(m ? 6 : 5);
            for (auto &v : l)
                cin >> v;
            holes[m].push_back(l);
        }
    }
    for (auto &t : rel)
        for (auto &v : t)
            cin >> v;
    for (auto &v : src)
        cin >> v;
    for (auto &v : dst)
        cin >> v;
    labels();
    assert(cin);
    assert(holes[2].size() == 184);
    for (int &v : keep)
        cin >> v;
    while (get()) {
        int n;
        cin >> reverse_pair >> n;
        assert(cin && n >= 1 && n <= rows);
        vector<int> reps(n);
        for (auto &r : reps)
            cin >> r;
        assert(cin);
        empty_pass();
        build_support();
        all_nulls.clear();
        for (int i = 0; i < (int)nulls.size(); i++)
            all_nulls.push_back(i);
        trials = 0;
        auto preliminary = nodes;
        fill(out, out + M, 0);
        fill(emit, emit + M, 0);
        nodes = 0;
        for (int m = 0; m < 2; m++)
            walk(m, -1);
        for (int r : reps)
            walk(2, r);
        cout << "complete " << jid << " " << nulls.size() << " " << preliminary << " " << nodes
             << " " << trials;
        for (int i = 0; i <= cap; i++)
            cout << " " << emit[i];
        cout << endl;
    }
}
