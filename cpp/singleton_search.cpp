// Check the stronger singleton-plain bounds of singleton-plains.md.
// C++20. Feed this program via singleton_plains.py, with assertions enabled.
#include "singleton_joints.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <utility>
#include <vector>

#ifdef NDEBUG
#error Keep assertions enabled
#endif

namespace {
using std::array;
using std::cin;
using std::cout;
using std::vector;
using Word = array<int, 5>;
using Bits = vector<std::uint64_t>;
using Profile = array<int, 3>;

constexpr int labels = 6561; // 3^8
constexpr int all = (1 << 12) - 1;
constexpr int powers[] = {1, 3, 9, 27, 81};

// A slice at p = fg, indexed by d, gives the trit for b in the chosen
// source defg and the trit for c in the chosen target edfg, for each e.
int digit(int u, int e) {
    return (u / powers[e]) % 3 + 3 * ((u / 81 / powers[e]) % 3);
}

int reverse_pair(int x) { return 3 * (x % 3) + x / 3; }

struct Port {
    int triple, rotation;
    // Read the trit pair as two indices of starts, in suffix order.
    int encode[5][9], decode[5][9];

    int starts(int i, int j, int u) const {
        return encode[j][digit(u, j - (j > i))];
    }
};

struct End { int pair, place; };
Port port[12][5];
End ends[30][3];
int pair_id[12];  // index in lexicographic order of all 42 ordered pairs
vector<int> signals;
vector<Profile> profiles[2];  // no singleton plain, at least one
bool exceptional[70];
int known[12]; // places where a word without singleton plains is required
vector<Word> candidates[12];
int projection[12][5][labels];

void read_tables() {
    int n;
    cin >> n;
    assert(n == 178473);
    std::bitset<labels> present;
    for (int i = 0; i < n; ++i) {
        Profile v;
        int k;
        cin >> v[0] >> v[1] >> v[2] >> k;
        profiles[k > 0].push_back(v);
        if (!k) for (int a : v) present.set(a);
    }
    for (int u = 0; u < labels; ++u) if (present[u]) signals.push_back(u);
    assert(profiles[0].size() == 4353 && signals.size() == 285);
    int seen[30][3]{};
    for (int p = 0; p < 12; ++p) {
        cin >> pair_id[p];
        for (int i = 0; i < 5; ++i) {
            auto& a = port[p][i];
            cin >> a.triple >> a.rotation;
            assert(a.triple >= 0 && a.triple < 30);
            assert(a.rotation == 1 || a.rotation == 2);
            ++seen[a.triple][a.rotation];
            ends[a.triple][a.rotation] = {p, i};
            for (int j = 0; j < 5; ++j) if (i != j) {
                int mask = 0;
                for (int z = 0; z < 9; ++z) {
                    int c;
                    cin >> c;
                    a.encode[j][z] = c;
                    a.decode[j][c] = z;
                    mask |= 1 << c;
                }
                assert(mask == 511);
            }
        }
    }
    for (auto& s : seen) assert(s[1] == 1 && s[2] == 1);
    assert(cin);
}

// First assign the words of the unexceptional slices at a pair.
// At exceptional slices keep only the digits already read by those words.
// Missing digits are free in this part of the test.
void make_choices(int p) {
    int mask = 0;
    vector<int> indices;
    std::bitset<labels> possible[5];
    for (int i = 0; i < 5; ++i) if (!exceptional[port[p][i].triple]) {
        mask |= 1 << i;
        indices.push_back(i);
    }
    known[p] = mask;
    for (int i = 0; i < 5; ++i) {
        bool free = !(mask >> i & 1);
        for (int u = 0; u < labels; ++u) {
            int code = 0;
            if (free) for (int j : indices)
                code = 9 * code + digit(u, j - (j > i));
            projection[p][i][u] = free ? code : u;
        }
        if (free) for (const auto& w : profiles[1])
            possible[i].set(projection[p][i][w[port[p][i].rotation]]);
    }
    // Index possible next words by the required agreements with earlier words.
    vector<vector<int>> index[5];
    int keys = 1;
    for (int i : indices) {
        index[i].resize(keys);
        for (int u : signals) {
            int code = 0;
            for (int j : indices) if (j < i)
                code = 9 * code + port[p][i].starts(i, j, u);
            index[i][code].push_back(u);
        }
        keys *= 9;
    }
    auto& out = candidates[p];
    out.clear();
    Word w{};
    int visited = 0;
    auto join = [&](auto&& self, unsigned step) -> void {
        if (step == indices.size()) {
            ++visited;
            for (int i = 0; i < 5; ++i) if (!(mask >> i & 1)) {
                int code = 0;
                for (int j : indices) {
                    int x = port[p][j].starts(j, i, w[j]);
                    code = 9 * code + port[p][i].decode[j][reverse_pair(x)];
                }
                if (!possible[i][code]) return;
                w[i] = code;
            }
            out.push_back(w);
            return;
        }
        int i = indices[step], code = 0;
        for (int j : indices) if (j < i)
            code = 9 * code + reverse_pair(port[p][j].starts(j, i, w[j]));
        for (int u : index[i][code]) {
            w[i] = u;
            self(self, step+1);
        }
    };
    join(join, 0);
    constexpr int counts[] = {1, 285, 9057, 29976, 10800, 1290};
    assert(visited == counts[indices.size()] && !out.empty());
}

void insert(Bits& x, int j) { x[j/64] |= std::uint64_t{1} << (j % 64); }
int length(int p) { return (candidates[p].size()+63)/64; }

struct Link {
    int target, place;
    vector<Bits> by_word;
};
vector<Link> adj[12];

// Each triple through 1 touches exactly two pairs through 1. Project its
// full table onto the information retained at those two endpoints.
void link(int t, int k) {
    const auto [p, i] = ends[t][k];
    const auto [q, j] = ends[t][3-k];
    static std::bitset<labels> allowed[labels];
    for (const Word& w : candidates[p]) allowed[w[i]].reset();
    for (const Profile& w : profiles[exceptional[t]]) {
        int a = projection[p][i][w[k]];
        int b = projection[q][j][w[3-k]];
        allowed[a].set(b);
    }
    auto& rule = adj[p].emplace_back();
    rule.target = q;
    rule.place = i;
    rule.by_word.resize(labels);
    for (const Word& w : candidates[p]) {
        auto& support = rule.by_word[w[i]];
        if (!support.empty()) continue;
        support.resize(length(q));
        for (int h = 0; h < int(candidates[q].size()); ++h)
            if (allowed[w[i]][candidates[q][h][j]]) insert(support, h);
    }
}

struct State : JointState {
    void require(int p, const Word& w) {
        for (int i = 0; i < 5; ++i) if (known[p] >> i & 1) {
            for (int j = 0; j < 5; ++j) if (i != j) {
                int value = port[p][i].starts(i, j, w[i]);
                preset(20*pair_id[p]+4*i+j-(j > i), value/3);
                if (!(known[p] >> j & 1))
                    preset(20*pair_id[p]+4*j+i-(i > j), value%3);
            }
        }
    }
};

// A probe can disprove a case when no choice at a suffix survives. If
// an assumption cannot be disproved, retain it. Never infer infeasibility
// from the number of attempts or the running time.
bool passes_probes(State& state) {
    for (int s = 0; s < 840; ++s) if (!(state.fixed[840+s] & 7)) {
        bool found = false;
        for (int a = 0; a < 3; ++a) if (!(state.fixed[840+s] & (64 << a))) {
            State child = state;
            child.choose(s, a);
            if (child.propagate()) {
                found = true;
                break;
            }
        }
        if (!found) return false;
    }
    return true;
}

struct Domain { Bits bits; int size; };
Domain sets[13][12];
int orbit_size[1290], assigned[12];
long long leaves, labelled, probes, branches;
bool check_prefix;

// The domains for one depth are borrowed from the parent unless a
// neighbour changes. Each overwritten bitset lives at the new depth.
int intersect(std::uint64_t* __restrict dst, const std::uint64_t* __restrict a,
              const std::uint64_t* __restrict b, int size) {
    int n = 0;
    for (int i = 0; i < size; ++i) {
        dst[i] = a[i] & b[i];
        n += std::popcount(dst[i]);
    }
    return n;
}

bool search(int remaining, array<Domain*, 12> d, int p) {
    if (!remaining) {
        ++leaves;
        labelled += orbit_size[assigned[p]];
        State state;
        for (int h = 0; h < 12; ++h) state.require(h, candidates[h][assigned[h]]);
        if (!state.propagate()) return false;
        ++probes;
        if (!passes_probes(state)) return false;
        cout << "undecided";
        for (int a : assigned) cout << ' ' << a;
        cout << std::endl;
        return true;
    }
    int depth = 12-std::popcount(unsigned(remaining));
    int r = p;
    if (depth) {
        r = std::countr_zero(unsigned(remaining));
        for (int i = remaining; i; i &= i-1) {
            int j = std::countr_zero(unsigned(i));
            if (d[j]->size < d[r]->size) r = j;
        }
    }
    // For five exceptions, first try propagation before a large final
    // split. Unchosen pairs are free. Only a contradiction discards it.
    if (check_prefix && depth >= 10 && d[r]->size > 1) {
        State state;
        for (int h = 0; h < 12; ++h)
            if (!(remaining >> h & 1)) state.require(h, candidates[h][assigned[h]]);
        if (!state.propagate()) return false;
    }
    int next = remaining ^ (1 << r);
    auto child = d;
    const Bits& choices = d[r]->bits;
    for (unsigned i = 0; i < choices.size(); ++i) {
        for (auto v = choices[i]; v; v &= v-1) {
            ++branches;
            int z = 64*i+std::countr_zero(v);
            assigned[r] = z;
            const auto& w = candidates[r][z];
            bool valid = true;
            for (const auto& rule : adj[r]) if (next >> rule.target & 1) {
                int q = rule.target;
                child[q] = &sets[depth+1][q];
                child[q]->size = intersect(child[q]->bits.data(), d[q]->bits.data(),
                                           rule.by_word[w[rule.place]].data(), d[q]->bits.size());
                if (!child[q]->size) {
                    valid = false;
                    break;
                }
            }
            if (valid && search(next, child, p)) return true;
        }
    }
    return false;
}

bool check(int k) {
    vector<int> exc(k);
    std::fill(exceptional, exceptional+70, false);
    for (int& t : exc) {
        cin >> t;
        assert(0 <= t && t < 30 && !exceptional[t]);
        exceptional[t] = true;
    }
    for (int j = 0; j < 840; ++j)
        type[j] = triple[j] < 30 && !exceptional[triple[j]];
    array<Domain*, 12> d;
    for (int p = 0; p < 12; ++p) {
        make_choices(p);
        adj[p].clear();
        for (auto& row : sets) row[p].bits.resize(length(p));
        d[p] = &sets[0][p];
        d[p]->size = candidates[p].size();
        std::fill(d[p]->bits.begin(), d[p]->bits.end(), 0);
        for (int j = 0; j < d[p]->size; ++j) insert(d[p]->bits, j);
    }
    for (int t = 0; t < 30; ++t) {
        link(t, 1);
        link(t, 2);
    }
    for (auto& arcs : adj)
        std::sort(arcs.begin(), arcs.end(), [](const Link& a, const Link& b) {
            return length(a.target) < length(b.target);
        });

    int p, n;
    cin >> p >> n;
    assert(known[p] == 31 && candidates[p].size() == 1290);
    auto& root = *d[p];
    root.size = n;
    std::fill(root.bits.begin(), root.bits.end(), 0);
    int total = 0;
    for (int j = 0; j < n; ++j) {
        Word w;
        for (int& a : w) cin >> a;
        int u = std::find(candidates[p].begin(), candidates[p].end(), w)-candidates[p].begin();
        assert(u < 1290 && !(root.bits[u/64] >> (u%64) & 1));
        cin >> orbit_size[u];
        total += orbit_size[u];
        insert(root.bits, u);
    }
    assert(cin && total == 1290);
    check_prefix = k >= 5;
    leaves = labelled = probes = branches = 0;
    if (search(all, d, p)) return false;
    cout << "checked " << k;
    for (int t : exc) cout << ' ' << t;
    cout << ' ' << leaves << ' ' << labelled << ' ' << probes << ' ' << branches << std::endl;
    return true;
}
} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_tables();
    read_joints();
    for (;;) {
        int k;
        cin >> k;
        assert(cin && -1 <= k && k <= 5);
        if (k < 0) break;
        if (!check(k)) return 1;
    }
}
