// Four-letter case of two_departures.py. Trace Y, testing necessary
// conditions on its complete set of selected starts at every step.
#include "interval_tables.hpp"
#include <string>

namespace {
struct Row {
    int next[2], own, other;
    int finish = -1, wire = -1, before = -1, call = -1;
};
Row graph[rows];
vector<int> heads;
int root, head_rule;

void read() {
    int n, nr, nt, ne, nh;
    cin >> n >> nr >> nt >> root >> head_rule >> ne >> nh;
    assert(n == 3519 && nt == 1925 && nr == 8 && ne == 72 && nh == 24);
    read_tables(n, nr, nt);
    for (int i = 0; i < ne; ++i) {
        int r;
        cin >> r;
        assert(0 <= r && r < rows);
        auto &e = graph[r];
        cin >> e.finish >> e.wire >> e.before >> e.call;
        assert(0 <= e.before && e.before < rows && e.finish >= rows + sixes);
    }
    heads.resize(nh);
    for (int &x : heads)
        cin >> x;
    for (Row &e : graph)
        cin >> e.next[0] >> e.next[1] >> e.own >> e.other;
    assert(cin);
}

bool used[sixes]{};
uint64_t nodes = 0, tested = 0;
int depth = 0;
bool allow_gap;
int first;
uint64_t complete;
// With a formal finish the calls at the two disagreement positions
// need not be opposites. The chosen half still uses only P and B.
bool has_predecessor() {
    for (const auto &r : graph) {
        if (r.next[0] != first && r.next[1] != first) continue;
        if (!used[r.own - rows] && !used[r.other - rows]) return true;
    }
    return false;
}

void trace(int x, int k) {
    ++nodes;
    depth = max(depth, k);
    auto &e = graph[x];
    int s = e.own - rows;
    assert(!used[s]);
    used[s] = true;
    Checkpoint a;
    for (int b = 0; b < 2; ++b) {
        int v = e.next[b];
        auto &dest = graph[v];
        if ((allow_gap ? dest.call >= 0 : dest.call == b) && propagate(dest.finish)) {
            ++tested;
            // The suffix set of Y must now equal the exact path traced.
            bool ok = true;
            for (int i = 0; i < sixes && ok; i++)
                ok = propagate(rows + i, used[i]);
            if (ok) {
                ++complete;
                if (!allow_gap || has_predecessor())
                    throw logic_error("A possible Y path survived");
            }
        }
        a.restore();
        if (!used[dest.own - rows] && propagate(v)) trace(v, k + 1);
        a.restore();
    }
    used[s] = false;
}

void solve(int a) {
    first = a;
    auto &wire = tables.at(graph[a].wire);
    int old = wire.rule;
    wire.rule = head_rule;
    bool possible = initialize();
    auto &q = graph[graph[a].before];
    if (possible && propagate(root) &&
        (allow_gap || (propagate(q.own, 0) && propagate(q.other, 0))))
        trace(a, 1);
    wire.rule = old;
}
} // namespace

int main(int argc, char **argv) {
    if (argc > 1) {
        assert(argc == 2 && std::string(argv[1]) == "--open");
        allow_gap = true;
    }
    read();
    for (int a : heads) {
        auto start = nodes;
        solve(a);
        std::cout << a << " " << nodes - start << " " << tested << " " << depth << std::endl;
    }
    if (allow_gap)
        std::cout << "Tested both predecessors for " << complete << " complete paths" << std::endl;
    std::cout << "Total " << nodes << " endings " << tested << " depth " << depth << std::endl;
}
