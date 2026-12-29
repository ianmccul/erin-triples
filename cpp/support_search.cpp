// Upper bounds on the set of products in an Erin cover.
// C++20 helper for product_inclusions.py. See product-inclusions.md.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <utility>
#include <vector>

#ifdef NDEBUG
#error This checker requires assertions
#endif

namespace {
using Word = std::uint64_t;
using Queue = unsigned __int128;
constexpr int sites = 35, cubes = 70, variables = sites + cubes;
constexpr int slots = 24;
using Pattern = std::array<unsigned char, slots>;

// A site is an unordered four-set. Its variable is a pair of count
// matrices, indexed by the 24 ordered joint names on that set.
// A cube variable is a colouring of 12 edges. Its slots record which
// of three edges carry a given colour at an incoming or outgoing corner.
struct Corner {
    int cube, corner;
    std::array<int, 6> slot;
};
struct Link {
    int cube, slot;
    std::array<int, 3> forbidden;
};
struct Choice {
    int code;
    Pattern values;
};
std::array<std::array<Corner, 8>, sites> incidence;
std::array<std::array<Link, slots>, cubes> links;
std::array<std::array<int, slots>, cubes> site, entry;
std::vector<Choice> tables, colourings;
std::array<std::vector<Choice>, variables> choices;
std::array<Pattern, cubes> permits;

int cube_slot(const Corner& t, int a) {
    return 3*t.corner + a%3 + (a >= 3 ? 12 : 0);
}

void geometry() {
    for (auto& v : site) v.fill(-1);
    for (int j = 0; j < sites; ++j) {
        std::array<int, slots> checks{};
        for (auto& t : incidence[j]) {
            std::cin >> t.cube >> t.corner;
            assert(0 <= t.cube && t.cube < cubes && 0 <= t.corner && t.corner < 4);
            for (int i = 0; i < 6; ++i) {
                int k = cube_slot(t, i);
                int& p = t.slot[i];
                std::cin >> p;
                assert(0 <= p && p < slots && site[t.cube][k] == -1);
                site[t.cube][k] = j;
                entry[t.cube][k] = p;
                ++checks[p];
            }
        }
        for (int n : checks) assert(n == 2);
    }
    for (auto& cube : links) {
        for (auto& l : cube) {
            std::cin >> l.cube >> l.slot;
            assert(0 <= l.cube && l.cube < cubes && 0 <= l.slot && l.slot < slots);
            for (int& j : l.forbidden) std::cin >> j;
        }
    }
    for (int i = 0; i < cubes; ++i) {
        for (int k = 0; k < slots; ++k) {
            const auto& e = links[i][k];
            const auto& f = links[e.cube][e.slot];
            assert(e.cube != i && f.cube == i && f.slot == k && (e.slot < 12) != (k < 12));
            assert(site[i][k] == site[e.cube][e.slot] && entry[i][k] == entry[e.cube][e.slot]);
            for (int t = 0; t < 3; ++t) {
                assert(0 <= e.forbidden[t] && e.forbidden[t] < 3);
                assert(f.forbidden[e.forbidden[t]] == t);
            }
        }
    }
    for (int id = 0; id < 138*138; ++id) {
        Choice t{id, {}};
        for (auto& a : t.values) {
            int n;
            std::cin >> n;
            assert(0 <= n && n <= 3);
            a = n;
        }
        tables.push_back(t);
    }
    assert(std::cin);
    for (int code = 0; code < 531441; ++code) {  // 3^12
        Choice c{code, {}};
        int z = code;
        for (int e = 0; e < 4; ++e) {
            for (int d = 0; d < 4; ++d) {
                if (e == d) continue;
                int colour = z % 3;
                z /= 3;
                c.values[3*e+colour] |= 1 << (d - (d > e));
                c.values[12+3*d+colour] |= 1 << (e - (e > d));
            }
        }
        colourings.push_back(c);
    }
}

// Bit t of p allows the source at t and its forbidden partner both
// to be selected. At a singleton the selected pair must still be legal.
// A double forces at least one such coincidence, a triple all three.
bool possible(int size, int p) {
    if (size == 3) return p == 7;
    if (size == 2) return p != 0;
    return true;
}

int transport(int mask, const Link& link) {
    int other = 0;
    for (int t = 0; t < 3; ++t)
        if ((mask >> t) & 1) other |= 1 << link.forbidden[t];
    return other;
}

void make_choices() {
    std::array<Pattern, sites> bound;
    for (int j = 0; j < sites; ++j) {
        for (auto& a : bound[j]) {
            int v;
            std::cin >> v;
            assert(0 <= v && v <= 7);
            a = v;
        }
        auto& out = choices[j];
        out.clear();
        for (const auto& t : tables) {
            int i = 0;
            while (i < slots && possible(t.values[i], bound[j][i])) ++i;
            if (i == slots) out.push_back(t);
        }
        assert(!out.empty());
    }
    assert(std::cin);
    std::map<Pattern, int> previous;
    for (int i = 0; i < cubes; ++i) {
        auto& p = permits[i];
        for (int t = 0; t < slots; ++t) {
            p[t] = bound[site[i][t]][entry[i][t]];
            if (t >= 12) {
                const auto& back = links[i][t];
                p[t] = transport(p[t], links[back.cube][back.slot]);
            }
        }
        auto& out = choices[sites+i];
        if (previous.contains(p)) {
            out = choices[sites+previous.at(p)];
            continue;
        }
        previous[p] = i;
        out.clear();
        for (const auto& c : colourings) {
            int t = 0;
            for (; t < slots; ++t) {
                int n = std::popcount(c.values[t]);
                if (!possible(n, p[t])) break;
                if (n == 2 && !(c.values[t] & p[t])) break;
            }
            if (t == slots) out.push_back(c);
        }
        assert(!out.empty());
    }
}

// A rule says that when none of one variable's supporting choices
// remains, a specified set of another variable's choices can be removed.
using Bits = std::vector<Word>;
using Flags = std::array<Word, 4>;
struct Rule {
    int other;
    Bits supported, remove;
};
struct Domain {
    int words, offset;
    std::vector<Rule> rules;
    Flags all;
    std::vector<Flags> supports;
};
std::array<Domain, variables> domain;
int words;

void set(Bits& v, int j) { v[j/64] |= Word(1) << (j%64); }

void rule(int i, int j, const Bits& from, const Bits& to) {
    if (std::any_of(to.begin(), to.end(), [](Word x) { return x != 0; }))
        domain[i].rules.push_back({j, from, to});
}

void corner_rules(int j, const Corner& t) {
    const int c = sites+t.cube;
    // The six base-four digits give the three outgoing and three
    // incoming counts of the corner. Equality is imposed both ways.
    std::map<int, std::pair<Bits, Bits>> labels;
    auto get = [&](int key) -> auto& {
        auto& v = labels[key];
        if (v.first.empty()) {
            v.first.resize(domain[j].words);
            v.second.resize(domain[c].words);
        }
        return v;
    };
    int k = 0;
    for (const auto& z : choices[j]) {
        int key = 0;
        for (int i : t.slot) key = 4*key+z.values[i];
        set(get(key).first, k++);
    }
    k = 0;
    for (const auto& z : choices[c]) {
        int key = 0;
        for (int a = 0; a < 6; ++a)
            key = 4*key+std::popcount(z.values[cube_slot(t, a)]);
        set(get(key).second, k++);
    }
    for (const auto& item : labels) {
        const auto& [a, b] = item.second;
        rule(j, c, a, b);
        rule(c, j, b, a);
    }
}

void joint_rules(int i, int u) {
    const auto& e = links[i][u];
    int p = permits[i][u];
    int c = sites+i, d = sites+e.cube;
    for (int b = 1; b < 7; ++b) {
        // Empty and complete slots need only count agreement.
        int n = std::popcount(unsigned(b));
        if (n == 2 && (p == 0 || p == 7)) continue;
        Bits source(domain[c].words), target(domain[d].words);
        int k = 0;
        for (const auto& z : choices[d]) {
            if (z.values[e.slot] == b) set(target, k);
            ++k;
        }
        k = 0;
        for (const auto& z : choices[c]) {
            unsigned a = z.values[u];
            // A singleton forbids every coincidence. At a double
            // exclude only those coincidences outside the upper bound.
            if (std::popcount(a) == n && !(transport(a & (n == 1 ? 7 : ~p), e) & b))
                set(source, k);
            ++k;
        }
        rule(c, d, source, target);
    }
}

void make_rules() {
    words = 0;
    for (int i = 0; i < variables; ++i) {
        auto& d = domain[i];
        d.words = int(choices[i].size()+63)/64;
        d.offset = words;
        d.rules.clear();
        words += d.words;
    }
    for (int j = 0; j < sites; ++j)
        for (const auto& t : incidence[j]) corner_rules(j, t);
    for (int i = 0; i < cubes; ++i)
        for (int u = 0; u < slots; ++u) joint_rules(i, u);

    // Transpose the support masks to update several rules at once.
    for (auto& d : domain) {
        assert(d.rules.size() <= 64*d.all.size());
        d.all = {};
        d.supports.assign(64*d.words, Flags{});
        int j = 0;
        for (const auto& r : d.rules) {
            Word bit = Word(1) << (j%64);
            d.all[j/64] |= bit;
            for (int k = 0; k < d.words; ++k)
                for (Word v = r.supported[k]; v; v &= v-1)
                    d.supports[64*k+std::countr_zero(v)][j/64] |= bit;
            ++j;
        }
    }
}

struct State {
    Bits live;
    std::array<int, variables> size;
    std::array<Flags, variables> pending;
};

int first(Queue q) {
    assert(q);
    return Word(q) ? std::countr_zero(Word(q)) : 64+std::countr_zero(Word(q >> 64));
}

bool propagate(State& x, Queue todo) {
    while (todo) {
        int i = first(todo);
        todo &= todo-1;
        const auto& d = domain[i];
        Flags lost = x.pending[i];
        for (int k = 0; k < d.words; ++k) {
            for (Word v = x.live[d.offset+k]; v; v &= v-1) {
                const auto& supported = d.supports[64*k+std::countr_zero(v)];
                for (unsigned t = 0; t < lost.size(); ++t) lost[t] &= ~supported[t];
            }
        }
        for (unsigned t = 0; t < lost.size(); ++t) {
            // Supports cannot reappear in descendants of this state.
            x.pending[i][t] ^= lost[t];
            for (Word v = lost[t]; v; v &= v-1) {
                const auto& r = d.rules[64*t+std::countr_zero(v)];
                int j = r.other, count = 0;
                for (int k = 0; k < domain[j].words; ++k) {
                    Word& a = x.live[domain[j].offset+k];
                    Word del = a & r.remove[k];
                    count += std::popcount(del);
                    a ^= del;
                }
                if (count) {
                    x.size[j] -= count;
                    if (!x.size[j]) return false;
                    todo |= Queue(1) << j;
                }
            }
        }
    }
    return true;
}

int one(const State& x, int i) {
    const auto& d = domain[i];
    for (int k = 0; k < d.words; ++k) {
        Word v = x.live[d.offset+k];
        if (v) return 64*k+std::countr_zero(v);
    }
    std::abort();
}

bool assign(State& x, int i, int value) {
    const auto& d = domain[i];
    auto start = x.live.begin()+d.offset;
    assert(start[value/64] & (Word(1) << (value%64)));
    std::fill_n(start, d.words, Word(0));
    start[value/64] = Word(1) << (value%64);
    x.size[i] = 1;
    return propagate(x, Queue(1) << i);
}

Word nodes, leaves, checks, found;
int kind;
bool all_ones_excluded = false;

// With every count fixed, find one compatible filling, if there is
// any. The returned colouring is independently checked by Python.
bool compatible(const State& x, int i) {
    const auto& d = domain[i];
    for (const auto& r : d.rules) {
        if (r.other < sites) continue;
        const auto& e = domain[r.other];
        bool conflict = false;
        for (int k = 0; k < e.words; ++k) conflict |= bool(x.live[e.offset+k] & r.remove[k]);
        if (!conflict) continue;
        for (int k = 0; k < d.words; ++k)
            if (x.live[d.offset+k] & ~r.supported[k]) return false;
    }
    return true;
}

bool complete(State& x) {
    ++checks;
    int pick = -1;
    for (int i = sites; i < variables; ++i) {
        if (x.size[i] == 1 || (pick >= 0 && x.size[i] >= x.size[pick])) continue;
        if (!compatible(x, i)) pick = i;
    }
    if (pick < 0) return true;
    const auto& d = domain[pick];
    for (int k = 0; k < d.words; ++k) {
        for (Word v = x.live[d.offset+k]; v; v &= v-1) {
            State y = x;
            if (assign(y, pick, k*64+std::countr_zero(v)) && complete(y)) {
                x = std::move(y);
                return true;
            }
        }
    }
    return false;
}

void test_counts(State& x) {
    ++leaves;
    bool all_one = true;
    for (int i = 0; i < sites && all_one; ++i)
        for (int n : choices[i][one(x, i)].values)
            if (n != 1) all_one = false;

    // With only singleton joints every product is zero, hence this
    // particular count vector has the identical test in every instance.
    if (all_one && all_ones_excluded) return;
    if (!complete(x)) {
        if (all_one) all_ones_excluded = true;
        return;
    }
    ++found;
    std::cout << "field " << kind;
    for (int i = sites; i < variables; ++i)
        std::cout << ' ' << choices[i][one(x, i)].code;
    std::cout << std::endl;
}

double priority(const State& x, int j) {
    // Branch order only. For some of the large tests, break ties
    // using the sizes of the neighbouring lists.
    double score = x.size[j];
    if (kind == 11 || kind == 7 || kind == 20) {
        score = 0;
        for (const auto& t : incidence[j]) score += std::log(x.size[sites+t.cube]+1);
    } else if (kind == 1 || kind == 4 || kind == 29) {
        int sum = 0;
        for (const auto& t : incidence[j])
            for (int u = 0; u < 4; ++u)
                if (u != t.corner) sum += x.size[site[t.cube][3*u]];
        score /= sum+1;
    } else if (kind == 6 || kind == 17) {
        int sum = 0;
        for (const auto& t : incidence[j]) sum += x.size[sites+t.cube];
        score *= std::sqrt(1.+sum);
    } else if (kind == 37) {
        double sum = 0;
        for (const auto& t : incidence[j])
            sum += double(x.size[sites+t.cube])/choices[sites+t.cube].size();
        score /= sum+.5;
    }
    return score;
}

void search(State& x) {
    ++nodes;
    int pick = -1;
    double best = 0;
    for (int j = 0; j < sites; ++j) {
        if (x.size[j] == 1) continue;
        double score = priority(x, j);
        if (pick < 0 || score < best) {
            pick = j;
            best = score;
        }
    }
    if (pick < 0) {
        test_counts(x);
        return;
    }
    const auto& d = domain[pick];
    for (int k = 0; k < d.words; ++k) {
        for (Word v = x.live[d.offset+k]; v; v &= v-1) {
            State y = x;
            if (assign(y, pick, 64*k+std::countr_zero(v))) search(y);
        }
    }
}

void solve() {
    nodes = leaves = checks = found = 0;
    make_choices();
    make_rules();
    State x;
    x.live.assign(words, 0);
    for (int i = 0; i < variables; ++i) {
        x.size[i] = int(choices[i].size());
        x.pending[i] = domain[i].all;
        for (int j = 0; j < x.size[i]; ++j)
            x.live[domain[i].offset+j/64] |= Word(1) << (j%64);
    }
    if (propagate(x, (Queue(1) << variables)-1)) search(x);
    std::cout << "done " << kind << ' ' << nodes << ' ' << leaves << ' '
              << checks << ' ' << found << std::endl;
}
} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    geometry();
    while (std::cin >> kind && kind > 0) solve();
    assert(std::cin && kind == 0);
}
