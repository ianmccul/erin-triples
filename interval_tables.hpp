#pragma once
// Common binary tables for the interval checks in two_departures and three_intervals.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <utility>
#include <vector>
#ifdef NDEBUG
#error Keep assertions enabled
#endif

namespace {
using namespace std;
using Mask = uint32_t;
constexpr int rows = 2520, sixes = 840, bits = 12;

// The option mask of a table is restricted each time a bit is set.
// For each surviving subset store the bits common to every option,
// using two bit positions per variable for false and true.
struct Rule {
    Mask all{};
    array<Mask, 2 * bits> options{};
    vector<Mask> common;

    void read() {
        int width, length;
        cin >> width >> length;
        assert(0 < width && width <= bits && 0 < length && length <= 17);
        all = (1u << length) - 1;
        common.resize(all + 1);
        common[0] = (1u << (2 * width)) - 1;
        for (int i = 0; i < length; i++) {
            Mask word;
            cin >> word;
            assert(word < (1u << width));
            Mask trail = 0;
            for (int j = 0; j < width; j++) {
                int index = 2 * j + ((word >> j) & 1);
                trail |= 1u << index;
                options[index] |= 1u << i;
            }
            for (int j = 0; j < (1 << i); j++)
                common[j + (1 << i)] = common[j] & trail;
        }
    }
};

struct Table {
    int rule;
    Mask live;
    array<int, bits> vars{};
};
struct Link {
    int table, column;
};

vector<Rule> rules;
vector<Table> tables;
vector<vector<Link>> links;

void read_tables(int n, int nr, int nt) {
    rules.resize(nr);
    for (Rule &r : rules)
        r.read();
    links.resize(n);
    tables.resize(nt);
    for (int i = 0; i < nt; ++i) {
        auto &t = tables[i];
        cin >> t.rule;
        int width = popcount(rules.at(t.rule).common[0]) / 2;
        for (int j = 0; j < width; j++) {
            cin >> t.vars[j];
            links.at(t.vars[j]).push_back({i, j});
        }
    }
    assert(cin);
}

vector<int> todo, trail;
vector<int8_t> value;
vector<pair<int, Mask>> changes;

void schedule(const Table &t, Mask m) {
    while (m) {
        int b = countr_zero(m);
        m &= m - 1;
        todo.push_back(2 * t.vars[b / 2] + b % 2);
    }
}

bool propagate(int x, int b = 1) {
    todo.clear();
    todo.push_back(2 * x + b);
    while (!todo.empty()) {
        int z = todo.back();
        todo.pop_back();
        int v = z / 2, flag = z % 2;
        if (value[v] != -1) {
            if (value[v] != flag) return false;
            continue;
        }
        trail.push_back(v);
        value[v] = flag;
        for (auto edge : links[v]) {
            auto &t = tables[edge.table];
            const Rule &r = rules[t.rule];
            Mask before = t.live, after = before & r.options[2 * edge.column + flag];
            if (!after) return false;
            if (before == after) continue;
            changes.emplace_back(edge.table, before);
            t.live = after;
            schedule(t, r.common[after] ^ r.common[before]);
        }
    }
    return true;
}

struct Checkpoint {
    size_t nc = changes.size(), nf = trail.size();
    void restore() const {
        while (trail.size() > nf) {
            value[trail.back()] = -1;
            trail.pop_back();
        }
        while (changes.size() > nc) {
            auto [i, m] = changes.back();
            changes.pop_back();
            tables[i].live = m;
        }
    }
};

bool initialize() {
    value.assign(links.size(), -1);
    trail.clear();
    changes.clear();
    for (auto &t : tables)
        t.live = rules[t.rule].all;
    // Include unconditional bits in all tables.
    bool possible = true;
    for (const auto &t : tables) {
        const auto &rule = rules[t.rule];
        for (Mask m = rule.common[rule.all]; m; m &= m - 1) {
            int b = countr_zero(m);
            if (!propagate(t.vars[b / 2], b % 2)) possible = false;
        }
        if (!possible) break;
    }
    return possible;
}
} // namespace
