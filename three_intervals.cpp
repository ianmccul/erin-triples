// Verify the last six cases of three_intervals.py. See three-intervals.md.
// Input includes the binary nullspace, the incidence and increment tables,
// and the local constraints for the two intervals in one planned part.
#include "interval_tables.hpp"
#include <bitset>
#include <string>

namespace {
constexpr int size_part = 280;
using Support = bitset<size_part>;
int neighbours[size_part][3][2], change[91][size_part];
vector<Support> basis;
struct Row {
    int next[2], x, y, suffix;
    int head = -1, cut = -1, end = -1;
};
Row graph[rows];
struct Patch {
    int vertex, table, rule[3];
};
vector<Patch> patches;
vector<int> heads;
uint64_t candidates, initial, with_head, nodes;
int longest;
bool used[sixes];

void read() {
    int dim;
    cin >> dim;
    assert(dim == 16 || dim == 22);
    for (int i = 0; i < dim; i++) {
        string s;
        cin >> s;
        assert(s.size() == size_part && s.find_first_not_of("01") == string::npos);
        reverse(s.begin(), s.end());
        basis.emplace_back(s);
    }
    for (auto &vertex : neighbours)
        for (auto &e : vertex)
            for (int &j : e) {
                cin >> j;
                assert(j >= 0 && j < size_part);
            }
    for (auto &row : change)
        for (int &x : row)
            cin >> x;

    int n, nr, nt, np, nh;
    cin >> n >> nr >> nt >> np >> nh;
    assert(nh == 72 && np == 1096);
    read_tables(n, nr, nt);
    patches.resize(np);
    for (Patch &p : patches) {
        cin >> p.vertex >> p.table;
        int width = popcount(rules.at(tables.at(p.table).rule).common[0]) / 2;
        for (int &r : p.rule) {
            cin >> r;
            assert(popcount(rules.at(r).common[0]) == 2 * width);
        }
    }
    heads.resize(nh);
    for (int &r : heads) {
        int a, b, c, d;
        cin >> r >> a >> b >> c >> d;
        graph[r].head = a;
        graph[b].cut = c;
        graph[r].end = d;
    }
    for (Row &e : graph)
        cin >> e.next[0] >> e.next[1] >> e.x >> e.y >> e.suffix;
    assert(cin);
}

// Trace the ordinary plan, never the altered calls. The cut between
// intervals can occur at any of the first 140 joins.
void trace(int r, int target, int k, bool second) {
    ++nodes;
    longest = max(longest, k);
    Row &here = graph[r];
    assert(!used[here.suffix]);
    used[here.suffix] = true;
    Checkpoint saved;
    for (int u : here.next) {
        if (k == size_part) {
            if (u == target && second) throw logic_error("A possible complete path survived");
            continue;
        }
        Row &e = graph[u];
        if (used[e.suffix]) continue;
        if (!second && e.cut >= 0) {
            assert(k <= 140);
            if (propagate(e.cut)) trace(u, target, k + 1, true);
            saved.restore();
        }
        if (second || k < 140) {
            if (propagate(second ? e.y : e.x)) trace(u, target, k + 1, second);
            saved.restore();
        }
    }
    used[here.suffix] = false;
}

int v[size_part], colour[size_part];
void test() {
    // Check all integer counter increments, then solve using the two
    // tables at each vertex and the order constraints on the paths.
    for (auto &delta : change) {
        int total = 0;
        for (int i = 0; i < size_part; i++)
            total += delta[i] * v[i];
        if (total) return;
    }
    ++candidates;
    for (const Patch &p : patches)
        tables[p.table].rule = p.rule[1 + v[p.vertex]];
    if (!initialize()) return;
    ++initial;
    bool hit = false;
    for (int r : heads) {
        Checkpoint saved;
        if (propagate(graph[r].head)) {
            hit = true;
            trace(r, graph[r].end, 1, false);
        }
        saved.restore();
    }
    if (hit) ++with_head;
}

void signs(const Support &selected) {
    // Each active C-triple must have two nonzero entries of opposite
    // sign. The resulting graph of sign constraints must be bipartite.
    fill_n(colour, size_part, 0);
    int q[size_part], tail = 0, components = 0;
    for (int i = 0; i < size_part; i++) {
        if (!selected[i] || colour[i]) continue;
        int first = tail;
        colour[i] = ++components;
        q[tail++] = i;
        while (first < tail) {
            int j = q[first++];
            for (auto &e : neighbours[j]) {
                assert(selected[e[0]] != selected[e[1]]);
                int h = selected[e[0]] ? e[0] : e[1];
                if (colour[h] == -colour[j]) continue;
                if (colour[h]) return;
                colour[h] = -colour[j];
                q[tail++] = h;
            }
        }
    }
    assert(components > 0 && components < 31);
    for (unsigned mask = 0; mask < (1u << components); mask++) {
        for (int i = 0; i < size_part; i++) {
            int a = colour[i];
            v[i] = !a ? 0 : (((a < 0) ^ bool(mask & (1u << (abs(a) - 1)))) ? -1 : 1);
        }
        bool ok = true;
        for (int i = 0; i < size_part && ok; i++)
            if (!v[i]) {
                // A nonzero successor fixes lambda here. Three equal
                // forced values cannot encode a single planned visit.
                int sum = 0;
                for (auto &e : neighbours[i])
                    sum += v[e[0]];
                if (abs(sum) == 3) ok = false;
            }
        if (ok) test();
    }
}

void solve() {
    Support selected;
    for (unsigned i = 1; i < (1u << basis.size()); i++) {
        selected ^= basis[countr_zero(i)];
        signs(selected);
    }
    cout << candidates << " " << initial << " " << with_head << " " << nodes << " " << longest
         << endl;
}
} // namespace

int main() {
    read();
    solve();
}
