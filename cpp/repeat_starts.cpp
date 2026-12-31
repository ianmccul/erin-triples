// The 120 starts with 7 in sixths must be fixed as a set by one
// relabelling. No symmetry is imposed on the other 720 sixes.
// Inputs are generated and checked in repeat_starts.py.
#define ERIN_AS_LIBRARY
#define ERIN_ALL_SUFFIXES
#ifndef ERIN_PROBES
#define ERIN_PROBES 52
#endif
#ifndef ERIN_COST
#define ERIN_COST 740
#endif
#include "start_symmetry.cpp"

namespace {
using Count = long long;
int order, k, choices[30][3][5];
Count powers[31];
set<Count> examples;
Count covered, live, tested, positives, good, forks;
bool only_filter;

// Enough to find one completion, regardless of how many there are.
bool possible(Store &a) {
    ++nodes;
    Node p;
    int state = probe(a, p);
    if (state == -1)
        return false;
    if (state == -2)
        return true;
    int m = a.n, z = a.score;
    for (int i = 0; i < p.n; ++i) {
        if (a.prop(p.option[i]) && possible(a))
            return true;
        a.undo(m, z);
    }
    return false;
}

void check(Store &a, Count code, bool strict) {
    ++tested;
    live += 1 + strict;
    // Each representative is recorded even if there is an example.
    cout << 2 * code + strict << '\n';
    if (examples.contains(code)) {
        ++good;
        positives += 1 + strict;
        return;
    }
    if (only_filter)
        return;
    Count before = nodes;
    if (possible(a)) {
        cerr << "New list " << code << " with starts ";
        for (int i = 0; i < N; i++) {
            unsigned t = a.a[L - N + i] & 7;
            assert(popcount(t) == 1);
            cerr << countr_zero(t);
        }
        cerr << '\n';
        exit(3);
    }
    forks += nodes - before > 1;
}

bool put(Store &a, int index, int value) {
    for (int j = 0; j < order; ++j)
        if (a.is[choices[index][value][j]] == 2)
            return false;
    for (int j = 0; j < order; ++j)
        if (!a.prop(choices[index][value][j]))
            return false;
    return true;
}

// A second relabelling interchanges orbits 0 and 1, 2 and 3, etc.
// Keep the lexicographically smaller word. At equality count once.
// A pair of unequal prefixes has weight two even if every continuation
// fails. This is why the two contributions below sum to 3^k overall.
void walk(Store &a, int d, Count code, bool strict) {
    if (d == k) {
        covered += 1 + strict;
        check(a, code, strict);
        return;
    }
    int m = a.n, z = a.score;
    for (int x = 0; x < 3; ++x) {
        if (put(a, d, x)) {
            int n = a.n, w = a.score;
            for (int y = strict ? 0 : x; y < 3; ++y) {
                bool smaller = strict || (x < y);
                if (put(a, d + 1, y))
                    walk(a, d + 2, 9 * code + 3 * x + y, smaller);
                else
                    covered += (1 + smaller) * powers[k - d - 2];
                a.undo(n, w);
            }
        } else {
            covered += (strict ? 6 : (5 - 2 * x)) * powers[k - d - 2];
        }
        a.undo(m, z);
    }
}

void run(const Store &root, string prefix) {
    int d = int(prefix.size());
    assert(d <= k && d % 2 == 0);
    bool strict = false, viable = true;
    Count code = 0;
    Store a = root;
    for (int i = 0; i < d; ++i) {
        int x = prefix[i] - '0';
        assert(0 <= x && x <= 2);
        if (i % 2 && !strict) {
            assert(prefix[i - 1] <= prefix[i]);
            strict = prefix[i - 1] < prefix[i];
        }
        code = 3 * code + x;
        viable = viable && put(a, i, x);
    }
    covered = live = tested = positives = good = nodes = forks = 0;
    Count expected = (1 + strict) * powers[k - d];
    if (viable)
        walk(a, d, code, strict);
    else
        covered = expected;
    assert(covered == expected && live <= covered && positives <= live);
    assert(only_filter || nodes >= tested - good);
    cout.flush();
    cerr << (d ? prefix : "-") << ' ' << covered << ' ' << live << ' ' << tested << ' '
         << positives << ' ' << good << ' ' << forks << ' ' << nodes << '\n';
}
}  // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    only_filter = argc == 2 && string(argv[1]) == "--filter";
    assert(argc == 1 || only_filter);
    init();
    Store root;
    assert(N == 840 && forced.size() == 60 && seed(root));
    cin >> order;
    assert(cin && (order == 2 || order == 3 || order == 5));
    k = 60 / order;
    powers[0] = 1;
    for (int i = 1; i <= k; ++i)
        powers[i] = 3 * powers[i - 1];
    set<int> seen;
    for (int r : forced)
        assert(seen.insert(r / 3).second);
    for (int i = 0; i < k; ++i) {
        for (int j = 0; j < order; ++j) {
            set<int> triple;
            for (int x = 0; x < 3; ++x) {
                int &r = choices[i][x][j];
                cin >> r;
                assert(cin && 0 <= r && r < U && r / 3 == choices[i][0][j] / 3);
                assert(triple.insert(r).second);
            }
            assert(seen.insert(choices[i][0][j] / 3).second);
        }
    }
    assert(seen.size() == 120);
    int num;
    cin >> num;
    assert(cin && num >= 0 && num <= 22);
    for (int i = 0; i < num; ++i) {
        Count word;
        cin >> word;
        assert(cin && word >= 0 && word < powers[k] && examples.insert(word).second);
    }
    string prefix;
    while (cin >> prefix)
        run(root, prefix == "-" ? "" : prefix);
    assert(cin.eof());
}
