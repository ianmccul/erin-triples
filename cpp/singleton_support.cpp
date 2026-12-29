// Infer the counts from bounds on the singleton-plain joint names.
// See singleton-sets.md. Input comes from singleton_sets.py.
#include "singleton_tables.hpp"

namespace {
int references;
uint32_t target[triples][2];

State initial() {
    State s{};
    for (int t = 0; t < triples; ++t) {
        int low, high;
        cin >> low >> high;
        for (int j = 0; j < references; ++j) cin >> target[t][j];
        build_triple(t, low, high, s);
    }
    assert(cin);
    std::fill(s.mask, s.mask+pairs, 31);
    std::fill(s.count, s.count+pairs, -1);
    // Defer a large pair until other pairs have reduced its lists.
    // A partial join is never used. Require all 42 joins to finish.
    int todo = pairs;
    while (todo) {
        Queue q;
        for (int p = 0; p < pairs; ++p) if (s.count[p] < 0 && build_pair(p, s)) {
            s.count[p] = tables[p].order.size();
            q.push(p);
            --todo;
        }
        assert(q.size && q.reduce(s));
    }
    return s;
}

int nodes, finished, attempts;
bool prove(State s) {
    ++nodes;
    // A reference suffices only if *every* surviving tuple, simultaneously
    // at all 70 triples, agrees with that one reference's integer counts.
    int common = (1 << references)-1;
    for (int t = 0; t < triples && common; ++t) {
        int p = pairs+t;
        const auto& table = tables[p];
        for (int j = 0; j < s.count[p] && common; ++j) {
            auto n = table.counts[table.order[j]];
            for (int h = 0; h < references; ++h)
                if (n != target[t][h]) common &= ~(1 << h);
        }
    }
    if (common) {
        ++finished;
        return true;
    }
    int best = labels+1, r = -1;
    for (int e = 0; e < links; ++e)
        if (s.length[e] > 1 && s.length[e] < best) {
            best = s.length[e];
            r = e;
        }
    if (r < 0) return false;
    vector<Slice> choices(values[r].begin(), values[r].begin()+best);
    for (Slice x : choices) {
        ++attempts;
        State child = s;
        child.exchange(r, position[r][x], 0);
        child.length[r] = 1;
        Queue q;
        for (int p : endpoint[r]) q.push(p);
        if (q.reduce(child) && !prove(child)) return false;
    }
    return true;
}
} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_geometry();
    for (;;) {
        int name;
        cin >> name;
        assert(cin);
        if (!name) return 0;
        cin >> references;
        assert(1 <= references && references <= 2);
        nodes = finished = attempts = 0;
        State s = initial();
        if (!prove(s)) {
            cout << "undecided " << name << std::endl;
            return 1;
        }
        cout << "checked " << name << ' ' << nodes << ' ' << attempts << ' '
             << finished << std::endl;
    }
}
