// Two searches for repeated passages in a 5,002. Input from reverse_pairs.py.
//   flow K        all necessary patterns with at most K mismatches
//   extra K       zero sums using only optional, mismatched pairs
//   match         place the remaining pairs by testing joint matchings
// See short-reverse.md. Build without NDEBUG, e.g. with -DERIN_PROBES=38.
#include <sstream>
#include <cstdlib>
#include <cassert>
#include <numeric>

// Reuse the solver unchanged. Its original command line function is unused.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main original_start_search
#include "start_symmetry.cpp"
#undef main
#pragma GCC diagnostic pop

namespace flow {
constexpr int Q = 420, S = 210, capacity = S * 12;
struct Option {
    int group, slot, cost, n, term[4];
};
Option action[capacity];
int countActions;
vector<int> required, byGroup[S], byTerm[2 * Q + 1];
bool used[S], blocked[capacity], mandatory[S];
int amount[Q + 1], position[Q + 1], live[Q], nLive, norm;
int cost, selected[S], depth, excluded[capacity], nExcluded, limit;
long long visits, totals[S + 1];
bool extras;

// Signed joint indices are 1..420 and their negatives. Maintain the
// list of nonzero coordinates, and the sum of their absolute values.
void change(int u, int sign) {
    int i = abs(u);
    if (!amount[i]) {
        position[i] = nLive;
        live[nLive++] = i;
    }
    norm -= abs(amount[i]);
    amount[i] += (u > 0 ? sign : -sign);
    norm += abs(amount[i]);
    if (!amount[i]) {
        int j = live[--nLive];
        live[position[i]] = j;
        position[j] = position[i];
    }
}
inline bool available(int i) {
    return !blocked[i] && !used[action[i].group] && cost + action[i].cost <= limit;
}
void search();
void take(int i) {
    auto &a = action[i];
    assert(available(i));
    used[a.group] = true;
    selected[depth++] = i;
    for (int k = 0; k < a.n; k++)
        change(a.term[k], 1);
    cost += a.cost;
    search();
    cost -= a.cost;
    for (int k = a.n - 1; k >= 0; k--)
        change(a.term[k], -1);
    depth--;
    used[a.group] = false;
}
void search() {
    visits++;
    // A cost-one option cancels at most four units. Each free option
    // belongs to a required group and can cancel at most two.
    int remainingFree = int(required.size()) - (depth - cost);
    if (norm > 4 * (limit - cost) + 2 * remainingFree)
        return;
    int target = -1, score = INT_MAX, bound = norm;
    for (int k = 0; k < nLive; k++) {
        int j = live[k], p = Q + (amount[j] > 0 ? -j : j);
        int can = 0, freeCount = 0;
        for (int r : byTerm[p])
            if (available(r)) {
                ++can;
                freeCount += !action[r].cost;
            }
        if (can < abs(amount[j]))
            return;
        bound -= min(abs(amount[j]), freeCount);
        int merit = 3 * can - 2 * abs(amount[j]) - 20 * int(freeCount > 0);
        if (merit < score) {
            target = p;
            score = merit;
        }
    }
    if (bound > 4 * (limit - cost))
        return;
    if (target < 0) {
        if (!extras)
            for (int g : required)
                if (!used[g]) {
                    for (int r : byGroup[g])
                        if (available(r))
                            take(r);
                    return;
                }
        // Any additional options must themselves sum to zero.
        // Enumerated separately by starting with the least such option.
        totals[cost]++;
        cout << cost;
        for (int k = 0; k < depth; k++) {
            const auto &a = action[selected[k]];
            cout << " " << a.group * 16 + a.slot;
        }
        cout << "\n";
        return;
    }
    // At least one of these options must occur. Branch on the first.
    int cut = nExcluded;
    for (int r : byTerm[target])
        if (available(r)) {
            take(r);
            blocked[r] = true;
            excluded[nExcluded++] = r;
        }
    while (nExcluded > cut)
        blocked[excluded[--nExcluded]] = false;
}
void run(int n, bool onlyExtras) {
    limit = n;
    extras = onlyExtras;
    assert(0 <= n && n <= S);
    int ng;
    cin >> ng;
    assert(ng == S);
    for (int g = 0; g < ng; g++) {
        int req, ar;
        cin >> req >> ar;
        assert(cin && 1 <= ar && ar <= 12);
        if (req)
            required.push_back(g);
        mandatory[g] = req;
        for (int k = 0; k < ar; k++) {
            int i = countActions++;
            auto &a = action[i];
            byGroup[g].push_back(i);
            cin >> a.cost >> a.n;
            a.group = g;
            a.slot = k;
            assert(cin && (a.cost == 1 || (a.cost == 0 && req)));
            assert(0 <= a.n && a.n <= 2 + 2 * a.cost);
            for (int j = 0; j < a.n; j++) {
                cin >> a.term[j];
                assert(cin && a.term[j] != 0 && abs(a.term[j]) <= Q);
                if (!extras || !req)
                    byTerm[Q + a.term[j]].push_back(i);
            }
        }
    }
    sort(required.begin(), required.end(),
         [](int a, int b) { return action[byGroup[a][0]].n < action[byGroup[b][0]].n; });
    for (auto &e : byTerm)
        sort(e.begin(), e.end(), [](int a, int b) { return action[a].cost < action[b].cost; });
    if (extras) {
        if (n > 0)
            for (int i = 0; i < countActions; i++)
                if (!mandatory[action[i].group]) {
                    take(i);
                    blocked[i] = true;
                }
    } else
        search();
    cerr << visits;
    for (int j = 0; j <= limit; j++)
        cerr << " " << totals[j];
    cerr << "\n";
}
} // namespace flow

namespace match {
constexpr int S = 210, entries = 16 * S;
int ids[S][6], loadbit[entries][8], width[entries];
bool defined[entries];
mask permissible[64][64];
bool legal(unsigned z) {
    unsigned src = z & 7, dst = z >> 3;
    return popcount(src) == popcount(dst) && (popcount(src) != 1 || src != dst);
}
void prep() {
    // f selects the fixed slots, v gives their actual values.
    // Store the permitted assignments, packing just the free slots.
    for (unsigned f = 0; f < 64; f++)
        for (unsigned v = 0; v < 64; v++)
            if ((v & f) == v)
                for (unsigned s = 0; s < 64; s++)
                    if (!(s & f) && legal(v | s)) {
                        int x = 0;
                        for (int k = 5; k >= 0; k--)
                            if (!(f >> k & 1))
                                x = 2 * x + ((s >> k) & 1);
                        permissible[f][v] |= 1ull << x;
                    }
    assert(popcount(permissible[0][0]) == 17);
}
bool constrain(ostringstream &stream, const vector<int> &pat) {
    bool fixed[S]{};
    int choice[S][4]{};
    stream << S << ' ' << S << ' ' << pat.size() << "\n";
    for (int code : pat) {
        assert(code >= 0 && code < entries && defined[code] && !fixed[code >> 4]);
        fixed[code >> 4] = true;
        // Insert a forced dummy variable to preserve all remaining indices.
        stream << 3 * (code >> 4) << " ";
        for (int j = 0; j < width[code]; j++) {
            int u = loadbit[code][j];
            choice[u / 24][u % 4] |= 1 << ((u / 4) % 6);
        }
    }
    stream << "\n";
    for (int i = 0; i < S; i++) {
        unsigned f = 0;
        for (int j = 0; j < 6; j++)
            if (fixed[ids[i][j] / 3])
                f |= 1u << j;
        mask allow = ~mask(0);
        // In a free slot the selection is common to all four joints.
        for (int k = 0; k < 4; k++) {
            assert((choice[i][k] & f) == unsigned(choice[i][k]));
            allow &= permissible[f][choice[i][k]];
        }
        if (!allow)
            return false;
        stream << 6 - popcount(f) << ' ' << allow;
        for (int j = 0; j < 6; j++)
            if (!(f >> j & 1))
                stream << ' ' << ids[i][j];
        stream << '\n';
    }
    return true;
}
void run() {
    prep();
    for (auto &row : ids)
        for (int &v : row) {
            cin >> v;
            assert(cin && v >= 0 && v < 3 * S);
        }
    int a;
    cin >> a;
    assert(cin && a >= 0 && a <= entries);
    while (a--) {
        int i;
        cin >> i;
        assert(cin && i >= 0 && i < entries && !defined[i]);
        defined[i] = true;
        cin >> width[i];
        assert(cin && width[i] >= 0 && width[i] <= 8);
        for (int j = 0; j < width[i]; j++) {
            cin >> loadbit[i][j];
            assert(cin && loadbit[i][j] >= 0 && loadbit[i][j] < 24 * S);
        }
    }
    int pat = 0, passed = 0, worked = 0;
    for (int l, num; cin >> l >> num;) {
        assert(l == pat + 1 && 0 <= num && num <= S);
        vector<int> p(num);
        for (int &v : p)
            cin >> v;
        assert(cin);
        pat++;
        ostringstream ss;
        if (!constrain(ss, p))
            continue;
        passed++;
        istringstream given(ss.str());
        auto *save = cin.rdbuf(given.rdbuf());
        if (kinds.size() > size_t(MT - S - 3))
            kinds.clear();
        init();
        cin.rdbuf(save);
        Store root;
        if (seed(root)) {
            worked++;
            mult = l;
            visit(root);
        }
    }
    assert(cin.eof());
    cerr << "summary " << pat << " " << passed << " " << worked << " " << nodes << " "
         << kinds.size() << "\n";
}
} // namespace match

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc >= 2);
    string mode = argv[1];
    if (mode == "match") {
        assert(argc == 2);
        match::run();
    } else {
        assert(argc == 3 && (mode == "flow" || mode == "extra"));
        flow::run(stoi(argv[2]), mode == "extra");
    }
}
