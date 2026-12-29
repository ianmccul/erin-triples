// A selection of six starts close to the 120 with one bell in sixths.
// See sixth-place.md. Include the same propagation and exhaustive branching
// as for the twenty passages, this time allowing seven count tables.
#define ERIN_SIXTH
#include "twenty_rule.cpp"
#include <vector>
#include <algorithm>

namespace {
constexpr int width = 120;
using Set = __uint128_t;
constexpr Set mark(int j) { return Set(1) << j; }
int wanted[width];
using Action = array<int,width>;
vector<Action> group;
int radius, slice = 0, parts = 1;
long long prefix = 0;
struct Totals {
    long long representatives = 0, weight = 0, leaves = 0, probes = 0;
    int deepest = 0;
};
Totals total[width + 1];
int misses[width];

// The least representative of each orbit of sorted subsets also has
// least prefixes. An earlier image of a prefix would give an earlier
// image of the whole set, possibly with still smaller elements inserted.
int orbit(int k, Set removed) {
    int identical = 0;
    for (const auto &g : group) {
        Set image = 0;
        for (int i = 0; i < k; i++)
            image |= mark(g[misses[i]]);
        Set diff = image ^ removed;
        if (!diff)
            ++identical;
        else if ((diff & -diff) & image)
            return 0;
    }
    assert(identical && group.size() % identical == 0);
    return group.size() / identical;
}

void check(int k, Set removed, int size) {
    // All 120 prescribed truth values are used. A missing start here
    // really is absent, though its group of six rows still has to occur.
    bool ok = true;
    for (int i = 0; i < width && ok; ++i)
        ok = fix(wanted[i], !(removed & mark(i)));
    nodes = calls = props = depth = 0;
    if (ok && outside(0)) {
        cout << "outside " << k;
        for (int i = 0; i < k; ++i)
            cout << " " << misses[i];
        cout << endl;
        exit(2);
    }
    undo(0,-1);
    fill(watch,watch + references,0);
    assert(size_ == 0 && done == 0 && exceptional == -1);
    auto &t = total[k];
    ++t.representatives;
    t.weight += size;
    t.leaves += nodes;
    t.probes += calls;
    t.deepest = max(t.deepest,depth);
}

void enumerate(int k, int start, Set removed) {
    int size = orbit(k,removed);
    if (!size)
        return;
    // Split the sorted list of triples across workers. Smaller subsets
    // are done once, by worker 0. Larger subsets inherit their prefix.
    if (k == 3 && prefix++ % parts != slice)
        return;
    if (k >= 3 || slice == 0)
        check(k,removed,size);
    if (k == radius)
        return;
    for (int i = start; i < width; ++i) {
        misses[k] = i;
        enumerate(k+1,i+1,removed | mark(i));
    }
}
} // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc==2 || argc==4);
    radius = stoi(argv[1]);
    assert(radius >= 0 && radius <= 9);
    if (argc==4) {
        slice = stoi(argv[2]);
        parts = stoi(argv[3]);
        assert(0<=slice && slice<parts);
    }
    load();
    fill(val,val+N,-1);
    for (int &x : wanted) {
        cin >> x;
        assert(cin && 0<=x && x<N);
    }
    int n;
    cin >> n;
    assert(cin && n==60);
    group.resize(n);
    for (Action &g : group) {
        Set seen = 0;
        for (int &j : g) {
            cin >> j;
            assert(cin && 0<=j && j<width && !(seen&mark(j)));
            seen |= mark(j);
        }
    }
    enumerate(0,0,0);
    for (int i=0; i<=radius; ++i) {
        const auto &t=total[i];
        cout << "radius " << i << " " << slice << " " << parts << " "
             << t.representatives << " " << t.weight << " " << t.leaves
             << " " << t.probes << " " << t.deepest << endl;
    }
}
