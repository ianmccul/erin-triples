// Hamming distance from the joint parities of a full cover or of Weeks.
// Prepared and verified by near_distance.py. See near-distance.md.
#ifdef __BMI2__
#include <immintrin.h>
#endif
#include <deque>
#include <map>
#include <unordered_map>
#include "near_domains.hpp"
using namespace std;
namespace {
using Input = array<unsigned, 70>;
vector<Input> refs;
// The short group is always first if present. Only seven cubes at
// most need changes to the domains of the full problem.
struct Instance {
    int id, k;
    Changes mods[cubes];
    vector<int> special;
    void read() {
        int n;
        cin >> id >> k >> n;
        assert(n == 5 || n == 6);
        for (int i = 0; i < n; i++) {
            int c, j;
            cin >> c >> j;
            assert(c >= 0 && c < 70 && j >= 0 && j < 12 && !(mods[c].omitted >> j & 1));
            mods[c].omitted |= 1 << j;
        }
        int c, j, a, b;
        cin >> c >> j >> a >> b;
        if (c >= 0) {
            assert(c < 70 && j >= 0 && j < 12 && a >= 0 && a < 3 && b >= 0 && b < 3 && a != b &&
                   !(mods[c].omitted >> j & 1));
            mods[c].special = j;
            mods[c].in = a;
            mods[c].out = b;
            special.push_back(c);
        }
        for (int v = 0; v < 70; v++)
            if (mods[v].omitted && v != c)
                special.push_back(v);
        assert(special.size() <= 7);
    }
};
vector<Instance> task;
Input read_input() {
    string s;
    cin >> s;
    assert(cin && s.size() == 840 && s.find_first_not_of("01") == s.npos);
    Input v{};
    for (int c = 0; c < 70; c++)
        for (int j = 0; j < 24; j++)
            v[c] |= unsigned(s[names[c][j]] - '0') << j;
    return v;
}
Input wk;
void read_all() {
    read_geometry();
    for (auto &line : names)
        for (int &i : line) {
            cin >> i;
            assert(cin && i >= 0 && i < 840);
        }
    int n;
    cin >> n;
    assert(n == 0 || n == 15304);
    refs.resize(n);
    for (auto &r : refs)
        r = read_input();
    cin >> n;
    task.resize(n);
    for (int i = 0; i < n; i++) {
        task[i].read();
        assert(task[i].id == i);
    }
    wk = read_input();
}
// The first two colours of any seven corners suffice.
int compress(unsigned p) {
#ifdef __BMI2__
    return _pext_u32(p, 0xdb6db);
#else
    int res = 0;
    for (int i = 0; i < 7; i++)
        res |= ((p >> (3 * i)) & 3u) << (2 * i);
    return res;
#endif
}
array<array<const Domain *, signatures>, 7> lookup;
deque<Domain> store;
long long checked, resolved, hits;
// Test the actual counts. If successful, exclude the entire count
// vector found, then test again to establish uniqueness on this parity.
bool attempt(int key, int j, int number, const Input &delta, const Input &v) {
    const auto &t = task[key];
    ++checked;
    for (int a = 0; a < int(t.special.size()); a++) {
        int c = t.special[a];
        const auto &m = t.mods[c];
        unsigned wanted = delta[c] ^ v[c];
        unsigned full = m.restored(wanted);
        int h = compress(full);
        assert(table[h].parity == full);
        auto &d = lookup[a][h];
        if (!d) {
            auto &change = store.emplace_back();
            m.filter(table[h], wanted, change);
            d = &change;
        }
        if (!d->all)
            return false;
        active[c] = d;
    }
    for (int i = 0; i < 70; i++)
        if (!t.mods[i].any()) {
            unsigned y = delta[i] ^ v[i];
            active[i] = &table[compress(y)];
            assert(active[i]->parity == y);
        }
    ++resolved;
    exclude_reference = false;
    State w;
    for (int c = 0; c < 70; c++)
        w[c] = active[c]->all;
    Queue q{(Mask(1) << 70) - 1};
    if (!search(w, q))
        return false;
    cout << "hit " << key << " " << j << " " << number;
    for (int c = 0; c < 70; c++) {
        const auto &d = *active[c];
        cout << " " << d.encoding[first(w[c])];
        for (int i = 0; i < 12; i++) {
            int low = bool(w[c] & d.slot[i].small);
            assert(!low || !(w[c] & ~d.slot[i].small));
            reference[c][i] = int(d.parity >> i & 1) + 2 * (1 - low);
        }
        w[c] = d.all;
        w.sent[c] = 0;
    }
    cout << endl;
    exclude_reference = true;
    if (search(w, q)) {
        cerr << "Multiple tables for " << key << " " << j << " " << number << endl;
        abort();
    }
    return true;
}

constexpr int N = 35, S = 1024;
int p[N][4], target[N], t0[N], starter[N], gen[24], vecs[S], lm[16];
Word fm[N], needed;
// Six parity differences per triangular face, in four six-bit fields.
int differences(int j) {
    int h = 0;
    for (; j; j &= j - 1)
        h ^= gen[countr_zero(unsigned(j))];
    return h;
}
struct Choice {
    int w, h, cost;
};
// For each prescribed subset of faces index the nonzero 24-bit
// patterns by the values they contribute. Lists are in weight order.
struct Candidates {
    unordered_map<int, vector<Choice>> maps[16];
    void init(int z) {
        vector<Choice> v;
        for (int x : vecs)
            if (int i = x ^ z; i)
                v.push_back({i, differences(i), popcount(unsigned(i))});
        sort(v.begin(), v.end(),
             [](const auto &a, const auto &b) { return tie(a.cost, a.w) < tie(b.cost, b.w); });
        for (auto c : v)
            for (int m = 0; m < 16; m++)
                maps[m][c.h & lm[m]].push_back(c);
    }
    const vector<Choice> &get(int m, int h) {
        auto f = maps[m].find(h & lm[m]);
        static const vector<Choice> empty;
        return f == maps[m].end() ? empty : f->second;
    }
    int mincost(int m, int h) {
        auto &v = get(m, h);
        return v.empty() ? 200 : v[0].cost;
    }
};
map<int, Candidates> catalogue;
Candidates *datax[N];
int getbits(int i) {
    int y = 0;
    for (int j = 0; j < 4; j++)
        y |= target[p[i][j]] << (6 * j);
    return y;
}
int getmask(int i, Word m) {
    int s = 0;
    for (int j = 0; j < 4; j++)
        s |= ((m >> p[i][j]) & 1) << j;
    return s;
}
void put(int i, int h) {
    for (int j = 0; j < 4; j++)
        target[p[i][j]] ^= (h >> (6 * j)) & 63;
}
int bound[N][16], chosen[N], length;
struct Step {
    int i, m, low;
};
Step plan[N];
int current[N], maxw, kind, id;
int greedy[N], sole[N], sizes[N];
long long histogram[200], visits, layouts, good;
bool emit, test;
// Each coset representative of a local pattern has the same prescribed
// corner sums. One change is represented by one entry in each of the
// 35 sites. A change adds by XOR to every reference parity.
void evaluate(int weight) {
    Input delta{};
    for (int c = 0; c < 70; c++)
        for (int j = 0; j < 24; j++) {
            int q = names[c][j];
            delta[c] |= ((current[q / 24] >> (q % 24)) & 1u) << j;
        }
    if (kind == 1)
        hits += attempt(id, weight, -1, delta, wk);
    else {
        assert(!refs.empty());
        for (int i = 0; i < int(refs.size()); i++)
            hits += attempt(id, weight, i, delta, refs[i]);
    }
}
// On the last visit to a face its required contribution is determined.
void visit(int k, int slack) {
    ++visits;
    if (k == length) {
        ++histogram[maxw - slack];
        for (int q : target)
            assert(q == 0);
        if (test)
            evaluate(maxw - slack);
        if (emit) {
            cout << id << " " << maxw - slack;
            for (int j = 0; j < N; j++)
                if (current[j])
                    cout << " " << j << " " << current[j];
            cout << "\n";
        }
        return;
    }
    auto [i, m, c] = plan[k];
    const auto &v = datax[i]->get(m, getbits(i));
    for (auto x : v) {
        if (x.cost > slack + c)
            break;
        put(i, x.h);
        current[i] = x.w;
        visit(k + 1, slack + c - x.cost);
        put(i, x.h);
    }
    current[i] = 0;
}
// At a face seen once by this support even the initial contribution
// is fixed. Take a lower bound on total cost from these requirements.
// The greedy ordering of sites affects only speed.
void layout(int k, Word seen, Word dup) {
    ++layouts;
    if (needed & ~seen)
        return;
    int cost = 0;
    Word only = seen & ~dup;
    for (int j = k - 1; j >= 0; j--) {
        int i = chosen[j], m = getmask(i, only);
        greedy[j] = i;
        sizes[i] = bound[i][m];
        cost += sizes[i];
        if (cost > maxw)
            return;
        sole[i] = popcount(unsigned(m));
    }
    ++good;
    int deg[N]{};
    for (int j = 0; j < k; j++)
        for (int f : p[chosen[j]])
            deg[f]++;
    Word single = only;
    for (int a = 0; a < k; a++) {
        int best = 0, q = -10000;
        for (int j = a; j < k; j++) {
            int i = greedy[j], m = popcount(single & fm[i]);
            int rate = m * 10 + sole[i];
            if (rate > q)
                best = j, q = rate;
        }
        swap(greedy[best], greedy[a]);
        int i = greedy[a];
        plan[a] = {i, getmask(i, single), sizes[i]};
        for (int f : p[i])
            if (--deg[f] == 1)
                single |= Word(1) << f;
    }
    length = k;
    visit(0, maxw - cost);
}
int freepos[N], nf;
// Sites whose prescribed corner vector is zero cost at least four
// if used. All other sites occur in the initial support.
void choose(int k, int j, int extra, Word seen, Word dup) {
    layout(k, seen, dup);
    if (extra < 4)
        return;
    for (int a = j; a < nf; a++) {
        int i = freepos[a];
        chosen[k] = i;
        choose(k + 1, a + 1, extra - 4, seen | fm[i], dup | (seen & fm[i]));
    }
}
void one_case() {
    if (test) {
        assert(0 <= id && id < int(task.size()) && task[id].k == kind);
        for (auto &v : lookup)
            v.fill(nullptr);
        store.clear();
    }
    nodes = leaves = checked = resolved = hits = 0;
    visits = layouts = good = 0;
    fill(begin(histogram), end(histogram), 0);
    needed = 0;
    for (int i = 0; i < N; i++)
        if (target[i])
            needed |= Word(1) << i;
    int k = 0, slack = maxw;
    nf = 0;
    Word seen = 0, dup = 0;
    for (int i = 0; i < N; i++) {
        int z = starter[i];
        auto [it, inserted] = catalogue.try_emplace(z);
        if (inserted)
            it->second.init(z);
        datax[i] = &it->second;
        int h = getbits(i);
        for (int m = 0; m < 16; m++)
            bound[i][m] = it->second.mincost(m, h);
        if (z) {
            chosen[k++] = i;
            slack -= bound[i][0];
            dup |= seen & fm[i];
            seen |= fm[i];
        } else
            freepos[nf++] = i;
    }
    if (slack >= 0)
        choose(k, 0, slack, seen, dup);
    cout << "complete " << id << " " << kind << " " << layouts << " " << good << " " << visits
         << " " << checked << " " << resolved << " " << nodes << " " << hits << " " << leaves;
    for (int i = 0; i <= maxw; i++)
        if (histogram[i])
            cout << " " << i << ":" << histogram[i];
    cout << endl;
}
} // namespace
int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 5);
    maxw = atoi(argv[1]);
    int a = atoi(argv[2]), b = atoi(argv[3]);
    assert(maxw >= 0 && maxw <= 80 && 0 <= a && a <= b);
    string mode = argv[4];
    emit = mode == "--dump";
    test = mode == "--test";
    assert(emit || test || mode == "--counts");
    if (test)
        read_all();
    for (int i = 0; i < N; i++)
        for (int &f : p[i])
            cin >> f, fm[i] |= Word(1) << f;
    for (int j = 0; j < 24; j++)
        for (int r = 0; r < 4; r++) {
            int x;
            cin >> x;
            gen[j] |= x << (6 * r);
        }
    for (int &w : vecs) {
        cin >> w;
        assert(!w || popcount(unsigned(w)) >= 4);
    }
    for (int m = 0; m < 16; m++)
        for (int j = 0; j < 4; j++)
            if ((m >> j) & 1)
                lm[m] |= 63 << (6 * j);
    int cases;
    cin >> cases;
    while (cases--) {
        cin >> id >> kind;
        for (int &w : starter) {
            cin >> w;
            assert(0 <= w && w < (1 << 24));
        }
        for (int &f : target) {
            cin >> f;
            assert(0 <= f && f < 64);
        }
        assert(cin);
        if (a <= id && id <= b)
            one_case();
    }
}
