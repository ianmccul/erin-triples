#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

#ifdef NDEBUG
#error Keep assertions enabled
#endif

namespace {
using std::array;
using std::cin;
using std::cout;
using std::uint32_t;
using std::vector;
using Slice = std::uint16_t;
using Word = array<Slice, 5>;

constexpr int pairs = 42, triples = 70, sites = 112, links = 210, labels = 6561;
constexpr int cap = 400000;
struct Profile {
    Word words{}; // Only the first three entries are used.
    int singles;
    uint32_t counts;
};

vector<Profile> profiles;
int degree[sites], edge[sites][5], endpoint[links][2];
int starts[pairs][5][labels][5];
int position[links][labels], seen[links][labels], stamp;

struct Table {
    vector<Word> tuples;
    vector<uint32_t> counts;
    vector<int> order;
    void add(const Word& w, uint32_t n = 0) {
        order.push_back(tuples.size());
        tuples.push_back(w);
        counts.push_back(n);
    }
    void clear() {
        order.clear();
        tuples.clear();
        counts.clear();
    }
} tables[sites];

vector<Slice> values[links];

void read_geometry() {
    int n;
    cin >> n;
    assert(n == 178473);
    profiles.resize(n);
    for (auto& a : profiles)
        cin >> a.words[0] >> a.words[1] >> a.words[2] >> a.singles >> a.counts;
    int assigned[sites][5]{};
    for (int p = 0; p < pairs; ++p) {
        degree[p] = 5;
        for (int i = 0; i < 5; ++i) {
            int t, k;
            cin >> t >> k;
            int other = t+pairs, e = p*5+i;
            degree[other] = 3;
            edge[p][i] = edge[other][k] = e;
            ++assigned[other][k];
            endpoint[e][0] = p;
            endpoint[e][1] = other;
            int power = 1;
            for (int j = 0; j < 5; ++j) if (j != i) {
                int map[9];
                for (int& v : map) cin >> v;
                for (int u = 0; u < labels; ++u) {
                    int z = (u/power)%3 + 3*((u/81/power)%3);
                    starts[p][i][u][j] = map[z];
                }
                power *= 3;
            }
        }
    }
    for (int b = pairs; b < sites; ++b)
        for (int j = 0; j < 3; ++j) assert(assigned[b][j] == 1);
    assert(cin);
}

// At any depth the active tuples and labels are prefixes of their
// respective lists. A deletion swaps to the end of that prefix. Restoring
// just the lengths therefore restores the sets, though not their order.
struct State {
    int mask[pairs]; // active slices of an ordered pair
    int count[sites];  // -1 means the pair constraint is still omitted
    int length[links];

    void exchange(int e, int i, int j) {
        std::swap(values[e][i], values[e][j]);
        position[e][values[e][i]] = i;
        position[e][values[e][j]] = j;
    }
};

struct Queue {
    bool pending[sites]{};
    int list[sites], size = 0;

    void push(int p) {
        if (!pending[p]) {
            pending[p] = true;
            list[size++] = p;
        }
    }

    bool reduce(State& state) {
        while (size) {
            int p = list[--size];
            pending[p] = false;
            int& n = state.count[p];
            if (n < 0) continue;
            auto& table = tables[p];
            ++stamp;
            for (int j = 0; j < n;) {
                const auto& w = table.tuples[table.order[j]];
                bool ok = true;
                for (int i = 0; i < degree[p]; ++i) {
                    if (p < pairs && !(state.mask[p] >> i & 1)) continue;
                    int e = edge[p][i];
                    if (position[e][w[i]] >= state.length[e]) {
                        ok = false;
                        break;
                    }
                }
                if (!ok) {
                    std::swap(table.order[j], table.order[--n]);
                    continue;
                }
                for (int i = 0; i < degree[p]; ++i)
                    if (p >= pairs || (state.mask[p] >> i & 1)) seen[edge[p][i]][w[i]] = stamp;
                ++j;
            }
            if (!n) return false;
            for (int i = 0; i < degree[p]; ++i) {
                if (p < pairs && !(state.mask[p] >> i & 1)) continue;
                int e = edge[p][i], before = state.length[e];
                for (int j = 0; j < state.length[e];) {
                    if (seen[e][values[e][j]] == stamp) ++j;
                    else state.exchange(e, j, --state.length[e]);
                }
                if (before != state.length[e])
                    push(endpoint[e][0]+endpoint[e][1]-p);
            }
        }
        return true;
    }
};

// At a pair the five words describe the same twenty sixes twice over.
// Reading at i then j must give the reverse of reading at j then i.
bool build_pair(int p, const State& s) {
    int order[5]{}, size = 0;
    for (int i = 0; i < 5; ++i) if (s.mask[p] >> i & 1) {
        int j = size++;
        order[j] = i;
        while (j && s.length[edge[p][order[j]]] < s.length[edge[p][order[j-1]]]) {
            std::swap(order[j], order[j-1]);
            --j;
        }
    }
    vector<vector<Slice>> index[5];
    int keys = 1;
    for (int i = 0; i < size; ++i) {
        int a = order[i], e = edge[p][a];
        index[i].resize(keys);
        for (int h = 0; h < s.length[e]; ++h) {
            Slice x = values[e][h];
            int code = 0;
            for (int j = 0; j < i; ++j)
                code = 9*code + starts[p][a][x][order[j]];
            index[i][code].push_back(x);
        }
        keys *= 9;
    }
    Word w{};
    auto join = [&](auto&& self, int i) -> bool {
        if (i == size) {
            tables[p].add(w);
            return tables[p].order.size() <= cap;
        }
        assert(0 <= i && i < 5);
        int a = order[i], code = 0;
        for (int j = 0; j < i; ++j) {
            int b = order[j], x = starts[p][b][w[b]][a];
            code = 9*code + 3*(x%3) + x/3;
        }
        for (Slice x : index[i][code]) {
            w[a] = x;
            if (!self(self, i+1)) return false;
        }
        return true;
    };
    tables[p].clear();
    return join(join, 0);
}

void build_triple(int t, int low, int high, State& s) {
    int p = t+pairs;
    auto& table = tables[p];
    table.clear();
    for (const auto& a : profiles)
        if ((a.singles & low) == low && !(a.singles & ~high))
            table.add(a.words, a.counts);
    s.count[p] = table.tuples.size();
    assert(s.count[p] > 0);
    for (int i = 0; i < 3; ++i) {
        int e = edge[p][i];
        values[e].clear();
        std::fill(position[e], position[e]+labels, -1);
        for (const Word& w : table.tuples) {
            int x = w[i];
            if (position[e][x] < 0) {
                position[e][x] = values[e].size();
                values[e].push_back(x);
            }
        }
        s.length[e] = values[e].size();
    }
}
} // namespace
