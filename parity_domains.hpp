#pragma once
// Common search at fixed joint-count parities. See joint-parity.md.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

#ifdef NDEBUG
#error This checker requires assertions
#endif

namespace {
using Word = std::uint64_t;
using Mask = unsigned __int128;
constexpr int cubes = 70, sites = 35, slots = 24, signatures = 1 << 14;
constexpr int colourings = 531441; // 3^12
using Field = std::array<int, cubes>;
struct State {
    Mask remaining[cubes], sent[cubes]{};
    Mask& operator[](int i) { return remaining[i]; }
};

int first(Mask x) {
    Word lo = Word(x);
    return lo ? std::countr_zero(lo) : 64 + std::countr_zero(Word(x >> 64));
}

int size(Mask x) {
    return std::popcount(Word(x)) + std::popcount(Word(x >> 64));
}

// A slot is one colour at a particular incoming or outgoing
// corner of a front cube. A joint joins two slots on different cubes.
struct Slot {
    Mask small{}; // count 0 or 1, as opposed to 2 or 3
    Mask singleton[3]{};
};

struct Domain {
    Slot slot[slots];
    Mask all{};
    std::vector<int> encoding;
    // Each colouring rules out some options at the other end of a joint.
    // Bits 0..23 exclude a small count, 24..47 a large count, and
    // 48+3*i+j the singleton paired with position j in slot i.
    std::vector<Mask> excluded;
    Mask common{};
    unsigned parity{};
};

struct Link {
    int cube, slot;
    int forbidden[3];
};

std::array<Domain, signatures> table;
std::array<std::array<Link, slots>, cubes> links;
std::array<const Domain*, cubes> active;
std::array<std::array<int, 12>, cubes> reference;
std::uint64_t nodes, leaves;
bool exclude_reference;

void add_choice(Domain& domain, int code, const int* pattern, unsigned parity) {
    if (domain.all) assert(domain.parity == parity);
    domain.parity = parity;
    assert(domain.encoding.size() < 128);
    Mask bit = Mask(1) << domain.encoding.size();
    domain.encoding.push_back(code);
    domain.all |= bit;
    Mask excluded = 0;
    for (int i = 0; i < slots; ++i) {
        auto& sets = domain.slot[i];
        unsigned m = pattern[i];
        int n = std::popcount(m);
        if (n <= 1) sets.small |= bit;
        if (n == 1) sets.singleton[std::countr_zero(m)] |= bit;
        // Equal parity is known. For n=3 all singleton partners
        // are excluded. For n=1 only the forbidden position is.
        excluded |= Mask(1) << (i + (n <= 1 ? slots : 0));
        if (n & 1) excluded |= Mask(m) << (2*slots + 3*i);
    }
    domain.common = domain.excluded.empty() ? excluded : domain.common & excluded;
    domain.excluded.push_back(excluded);
}

// Colours run from zero to two. Number the 12 directed edges in
// lexicographic order, omitting loops. An encoding is a 12-digit ternary
// number with edge zero as its least significant digit.
void make_domains() {
    for (int code = 0; code < colourings; ++code) {
        int pattern[slots]{};
        int z = code;
        for (int e = 0; e < 4; ++e) {
            for (int d = 0; d < 4; ++d) {
                if (e == d) continue;
                int a = z % 3;
                z /= 3;
                pattern[3*e+a] |= 1 << (d - (d > e));
                pattern[12+3*d+a] |= 1 << (e - (e > d));
            }
        }
        int key = 0;
        unsigned parity = 0;
        for (int i = 0; i < slots; ++i) {
            int n = std::popcount(unsigned(pattern[i]));
            parity |= unsigned(n & 1) << i;
            if (i < 21 && i % 3 < 2) key |= (n & 1) << (2*(i/3) + i%3);
        }
        add_choice(table[key], code, pattern, parity);
    }
    int lo = 128, hi = 0;
    for (const auto& d : table) {
        lo = std::min(lo, size(d.all));
        hi = std::max(hi, size(d.all));
    }
    assert(lo == 14 && hi == 69);
}

struct Queue {
    Mask waiting{};
    void add(int c) { waiting |= Mask(1) << c; }
    int pop() {
        int c = first(waiting);
        waiting &= waiting-1;
        return c;
    }
};

// Intersect the exclusions over every surviving colouring. As the list
// shrinks the intersection can only grow. Each bit need be sent once.
Mask exclusions(const Domain& domain, Mask choices) {
    if (choices == domain.all) return domain.common;
    Mask z = ~Mask(0);
    for (int offset : {0, 64}) {
        Word a = Word(choices >> offset);
        while (a) {
            z &= domain.excluded[offset + std::countr_zero(a)];
            a &= a-1;
        }
    }
    return z;
}

// A restricted range [begin,end) uses only the links in that range.
// In the optional relaxation skip cubes with a null domain entirely.
// Only a negative answer in the relaxation is used for pruning.
std::array<unsigned, cubes> internal;
template<int begin, int end, bool partial = false>
bool propagate(State& state, Queue q) {
    while (q.waiting) {
        int c = q.pop();
        Mask sent = exclusions(*active[c], state[c]);
        Mask fresh = sent & ~state.sent[c];
        state.sent[c] = sent;
        for (; fresh; fresh &= fresh-1) {
            int k = first(fresh);
            int i = k < 2*slots ? k % slots : (k-2*slots)/3;
            const auto& e = links[c][i];
            if constexpr (begin != 0 || end != cubes)
                if (e.cube < begin || e.cube >= end) continue;
            if constexpr (partial) if (!active[e.cube]) continue;
            const auto& b = active[e.cube]->slot[e.slot];
            Mask cut = k < slots ? b.small : k < 2*slots ? ~b.small :
                       b.singleton[e.forbidden[(k-2*slots) % 3]];
            Mask& y = state[e.cube];
            if (y & cut) {
                y &= ~cut;
                if (!y) return false;
                q.add(e.cube);
            }
        }
    }
    return true;
}

// Try both possible counts at one unresolved joint. Once all counts
// are fixed, branch only if a forbidden pair can still occur.
Word partial_limit;
template<int begin = 0, int end = cubes, bool partial = false>
bool search(State& state, Queue q) {
    ++nodes;
    // Give up only on the shortcut. A "true" answer will send
    // the whole vector through the ordinary exact search.
    if constexpr (partial) if (nodes > partial_limit) return true;
    if (!propagate<begin, end, partial>(state, q)) return false;
    int pick = -1, best = 129;
    Mask branch = 0;
    bool same = exclude_reference;
    for (int c = begin; c < end; ++c) {
        if constexpr (partial) if (!active[c]) continue;
        int n = size(state[c]);
        const auto& source = *active[c];
        if (!same) {
            if (n >= best) continue;
            // Neither the small nor the large count has been ruled out.
            unsigned pending = unsigned(~state.sent[c] & ~(state.sent[c] >> slots)) & 4095;
            if constexpr (partial) pending &= internal[c];
            if (pending) {
                best = n;
                pick = c;
                branch = state[c] & source.slot[std::countr_zero(pending)].small;
            }
            continue;
        }
        for (int i = 0; i < 12; ++i) {
            Mask low = state[c] & source.slot[i].small;
            if (low && low != state[c]) {
                if (n < best) {
                    pick = c;
                    best = n;
                    branch = low;
                }
                break;
            }
            if (same) {
                int count = int(source.parity >> i & 1) + (low ? 0 : 2);
                if (count != reference[c][i]) same = false;
            }
        }
    }
    if (pick < 0) {
        if (same) {
            ++leaves;
            return false;
        }
        for (int c = begin; c < end; ++c) {
            if constexpr (partial) if (!active[c]) continue;
            if (size(state[c]) < 2) continue;
            for (int i = 0; i < 12; ++i) {
                const auto& e = links[c][i];
                if constexpr (begin != 0 || end != cubes)
                    if (e.cube < begin || e.cube >= end) continue;
                if constexpr (partial) if (!active[e.cube]) continue;
                const auto& a = active[c]->slot[i];
                const auto& b = active[e.cube]->slot[e.slot];
                for (int j = 0; j < 3; ++j) {
                    Mask mask = a.singleton[j] & state[c];
                    if (mask && (b.singleton[e.forbidden[j]] & state[e.cube])) {
                        pick = c;
                        branch = mask;
                        break;
                    }
                }
                if (pick >= 0) break;
            }
            if (pick >= 0) break;
        }
    }
    if (pick < 0) return true;
    assert(branch && branch != state[pick] && !(branch & ~state[pick]));
    Queue changed;
    changed.add(pick);
    State child = state;
    child[pick] = branch;
    if (search<begin, end, partial>(child, changed)) {
        state = child;
        return true;
    }
    state[pick] ^= branch;
    return search<begin, end, partial>(state, changed);
}

Field get_field() {
    Field out;
    for (auto& v : out) {
        std::cin >> v;
        assert(0 <= v && v < signatures);
    }
    assert(std::cin);
    return out;
}

bool solve(const Field& base, const Field& delta, bool exclude) {
    State state;
    for (int c = 0; c < cubes; ++c) {
        active[c] = &table[base[c] ^ delta[c]];
        state[c] = active[c]->all;
    }
    exclude_reference = exclude;
    Queue q{(Mask(1) << cubes) - 1};
    if (!search(state, q)) return false;
    std::cout << "witness";
    for (int c = 0; c < cubes; ++c)
        std::cout << ' ' << active[c]->encoding[first(state[c])];
    std::cout << std::endl;
    return true;
}

void read_geometry() {
    make_domains();
    for (auto& cube : links) {
        for (auto& e : cube) {
            std::cin >> e.cube >> e.slot;
            assert(e.cube >= 0 && e.cube < cubes && e.slot >= 0 && e.slot < slots);
            for (int& j : e.forbidden) std::cin >> j;
        }
    }
    for (int c = 0; c < cubes; ++c) {
        for (int i = 0; i < slots; ++i) {
            const auto& e = links[c][i];
            const auto& f = links[e.cube][e.slot];
            assert(f.cube == c && f.slot == i && e.cube != c);
            for (int j = 0; j < 3; ++j) {
                assert(0 <= e.forbidden[j] && e.forbidden[j] < 3);
                assert(f.forbidden[e.forbidden[j]] == j);
            }
        }
    }
}

} // namespace
