// Optional C++20 backtracking for check_sparse.py. See balances.md.
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

#ifdef NDEBUG
#error Compile with assertions enabled
#endif

namespace {
constexpr int cubes = 70, sets = 35, max_colours = 1755;
using Mask = std::bitset<max_colours>;

struct State {
    std::array<Mask, cubes> domain;
    std::array<unsigned, sets> allowed;
};

struct Rule {
    Mask need, remove;
    int target;
};

struct Corner {
    int site;
    unsigned bit;
    Mask colourings;
    std::vector<Rule> rules;
};

struct Entry {
    int cube;
    Mask mask;
};

std::array<std::vector<Corner>, cubes> corners;
std::array<std::vector<std::array<Entry, 8>>, sets> tables;
std::array<int, cubes> rule_count;
std::uint64_t nodes = 0;

Mask read_mask() {
    std::string s;
    std::cin >> s;
    Mask result;
    int i = 0;
    for (auto p = s.rbegin(); p != s.rend(); ++p) {
        int digit = *p >= 'a' ? *p - 'a' + 10 : *p - '0';
        assert(digit >= 0 && digit <= 15);
        for (int b = 0; b < 4; ++b, ++i)
            if (digit & (1 << b)) result.set(i);
    }
    return result;
}

State read_model() {
    int n, k;
    std::cin >> n >> k;
    assert(n == cubes && k == sets);
    State base;
    for (auto& d : base.domain) d = read_mask();
    for (int s = 0; s < sets; ++s) {
        int count;
        std::cin >> count;
        assert(count > 0 && count <= 10);
        base.allowed[s] = (1u << count) - 1;
        tables[s].resize(count);
        for (int j = 0; j < count; ++j) {
            for (auto& entry : tables[s][j]) {
                std::cin >> entry.cube;
                entry.mask = read_mask();
                corners.at(entry.cube).push_back({s, 1u << j, entry.mask, {}});
            }
        }
    }
    // An implication links two cubes sharing exactly one four-set. The
    // target bits identify the table to which the implication belongs.
    for (int c = 0; c < cubes; ++c) {
        std::cin >> rule_count[c];
        for (int j = 0; j < rule_count[c]; ++j) {
            Mask need = read_mask();
            int d;
            std::cin >> d;
            Mask remove = read_mask();
            int placed = 0;
            for (const auto& dest : corners.at(d)) {
                if ((remove & dest.colourings) != remove) continue;
                for (auto& src : corners[c]) {
                    if (src.site != dest.site || src.bit != dest.bit) continue;
                    assert((src.colourings & need) == need);
                    src.rules.push_back({need, remove, d});
                    ++placed;
                }
            }
            assert(placed == 1);
        }
    }
    assert(std::cin);
    return base;
}

struct Queue {
    std::array<std::uint64_t, 2> waiting{};
    void add(int c) { waiting[c / 64] |= std::uint64_t(1) << (c % 64); }
    bool pop(int& c) {
        int i = waiting[0] ? 0 : 1;
        auto& bits = waiting[i];
        if (!bits) return false;
        c = 64 * i + std::countr_zero(bits);
        bits &= bits - 1;
        return true;
    }
};

bool restrict_tables(State& state, int k, unsigned keep, Queue& q) {
    if (!keep) return false;
    unsigned deleted = state.allowed[k] ^ keep;
    state.allowed[k] = keep;
    for (; deleted; deleted &= deleted - 1) {
        for (const auto& [c, mask] : tables[k][std::countr_zero(deleted)]) {
            auto& d = state.domain[c];
            if ((d & mask).none()) continue;
            d &= ~mask;
            if (d.none()) return false;
            q.add(c);
        }
    }
    return true;
}

bool propagate(State& state, Queue& q) {
    int c;
    while (q.pop(c)) {
        const auto& d = state.domain[c];
        for (const auto& p : corners[c]) {
            unsigned a = state.allowed[p.site];
            if (!(a & p.bit)) continue;
            if ((d & p.colourings).none()) {
                if (!restrict_tables(state, p.site, a ^ p.bit, q)) return false;
                continue;
            }
            for (const auto& r : p.rules) {
                if ((r.need & d).any()) continue;
                auto& target = state.domain[r.target];
                if ((target & r.remove).none()) continue;
                target &= ~r.remove;
                if (target.none()) return false;
                q.add(r.target);
            }
        }
    }
    return true;
}

// Search order only. Choose a set with few remaining tables, then prefer
// those whose neighbours have many singleton constraints and few choices.
int choose_set(const State& state) {
    int best = 11, index = -1;
    double score = -1;
    for (int k = 0; k < sets; ++k) {
        int size = std::popcount(state.allowed[k]);
        if (size <= 1 || size > best) continue;
        double impact = 0;
        for (const auto& entry : tables[k][0]) {
            int c = entry.cube;
            impact += double(rule_count[c]) / state.domain[c].count();
        }
        if (size < best || impact > score) {
            index = k;
            best = size;
            score = impact;
        }
    }
    return index;
}

int choose_cube(const State& state) {
    std::size_t best = max_colours + 1;
    int index = -1;
    for (int c = 0; c < cubes; ++c) {
        const auto& d = state.domain[c];
        auto size = d.count();
        if (size < 2 || size >= best) continue;
        for (const auto& p : corners[c]) {
            if (!(state.allowed[p.site] & p.bit)) continue;
            for (const auto& r : p.rules) {
                if ((d & ~r.need).any() && (state.domain[r.target] & r.remove).any()) {
                    index = c;
                    best = size;
                    break;
                }
            }
            if (index == c) break;
        }
    }
    return index;
}

void visit(State& state, Queue q) {
    ++nodes;
    if (!propagate(state, q)) return;
    int k = choose_set(state);
    if (k >= 0) {
        for (unsigned a = state.allowed[k]; a; a &= a - 1) {
            State child = state;
            Queue changed;
            if (restrict_tables(child, k, a & -a, changed)) visit(child, changed);
        }
        return;
    }
    int c = choose_cube(state);
    if (c >= 0) {
        for (int i = 0; i < max_colours; ++i) {
            if (!state.domain[c][i]) continue;
            State child = state;
            child.domain[c].reset().set(i);
            Queue changed;
            changed.add(c);
            visit(child, changed);
        }
        return;
    }
    // The Python caller reconstructs any witness and checks the actual calls.
    std::cout << "witness";
    for (const auto& d : state.domain) {
        assert(d.any());
        int j = 0;
        while (!d[j]) ++j;
        std::cout << ' ' << j;
    }
    std::cout << std::endl;
    std::exit(0);
}
}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    const State base = read_model();
    int count;
    std::cin >> count;
    assert(count > 0);
    for (int j = 0; j < count; ++j) {
        State state = base;
        Queue q;
        for (int c = 0; c < cubes; ++c) {
            state.domain[c] &= read_mask();
            q.add(c);
        }
        int forced;
        std::cin >> forced;
        bool ok = true;
        for (int i = 0; i < forced; ++i) {
            int k, v;
            std::cin >> k >> v;
            assert(k >= 0 && k < sets && v >= 0 && v < int(tables[k].size()));
            if (ok) ok = restrict_tables(state, k, 1u << v, q);
        }
        assert(std::cin);
        if (ok && std::all_of(state.domain.begin(), state.domain.end(),
                               [](const Mask& d) { return d.any(); })) visit(state, q);
    }
    std::cout << "complete " << count << ' ' << nodes << '\n';
}
