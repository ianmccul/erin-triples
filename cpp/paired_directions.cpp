// All common-row lists with the same answer in both directions at a
// corner. Keep a prefix only while each joint and back four is locally
// consistent. The surviving lists still need to be tested for completion.
// Input and the final check are in python/paired_directions.py.
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <utility>
#include <vector>

using namespace std;
using Mask = uint64_t;
constexpr int starts = 2520, groups = 1680;
struct Rule {
    Mask remaining;
    Mask yes[6];
    int count, row[6];
};
struct Entry { int rule; Mask yes; };
Rule rules[groups];
array<vector<Entry>, starts> incident;
int assigned[starts]; // 0 unknown, 1 present, -1 absent
int choices[30][2][2]; // question, direction, answer

void require(bool ok) {
    if (!ok) {
        cerr << "Invalid input or failed consistency check\n";
        exit(1);
    }
}

// On the way back restore every rule to the set of allowed local
// selections it had when we reached this fork.
struct Edit { Mask before; int rule; };
vector<Edit> edits;
vector<int> trail;
vector<pair<int, int>> pending;

bool assign(int row, int value) {
    if (assigned[row]) return assigned[row] == value;
    pending.clear();
    pending.emplace_back(row, value);
    while (!pending.empty()) {
        auto [x, v] = pending.back();
        pending.pop_back();
        if (assigned[x]) {
            if (assigned[x] != v) return false;
            continue;
        }
        assigned[x] = v;
        trail.push_back(x);
        for (const auto& e : incident[x]) {
            Rule& r = rules[e.rule];
            Mask next = r.remaining & (v == 1 ? e.yes : ~e.yes);
            if (!next) return false;
            if (next == r.remaining) continue;
            edits.push_back({r.remaining, e.rule});
            r.remaining = next;
            for (int k = 0; k < r.count; ++k) {
                int y = r.row[k];
                if (assigned[y]) continue;
                Mask with = next & r.yes[k];
                if (with == next) pending.emplace_back(y, 1);
                if (!with) pending.emplace_back(y, -1);
            }
        }
    }
    return true;
}

uint64_t accounted, passed;
void visit(int depth, uint32_t mask) {
    if (depth == 30) {
        ++accounted;
        ++passed;
        cout << mask << '\n';
        return;
    }
    auto n = trail.size(), m = edits.size();
    for (int answer : {0, 1}) {
        if (assign(choices[depth][0][answer], 1) && assign(choices[depth][1][answer], 1))
            visit(depth+1, mask | (uint32_t(answer) << depth));
        else
            accounted += uint64_t(1) << (29-depth);
        while (edits.size() > m) {
            auto e = edits.back();
            edits.pop_back();
            rules[e.rule].remaining = e.before;
        }
        while (trail.size() > n) {
            assigned[trail.back()] = 0;
            trail.pop_back();
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    auto read = []() {
        int row = -1;
        require(bool(cin >> row) && row >= 0 && row < starts);
        return row;
    };
    for (int i = 0; i < groups; ++i) {
        Rule& r = rules[i];
        require(bool(cin >> r.count >> r.remaining));
        require(r.count == (i < 840 ? 3 : 6));
        require(popcount(r.remaining) == (i < 840 ? 3 : 17));
        for (int j = 0; j < r.count; ++j) {
            r.row[j] = read();
            for (Mask a = r.remaining; a; a &= a-1)
                if (countr_zero(a) >> j & 1) r.yes[j] |= a & -a;
            incident[r.row[j]].push_back({i, r.yes[j]});
        }
    }
    for (auto& a : incident) require(a.size() == 3);
    for (int i = 0; i < 60; ++i) require(assign(read(), 1)); // common
    for (auto& q : choices) for (auto& d : q) {
        d[0] = read();
        d[1] = read();
        // Eliminate the third turn before branching.
        require(d[0] != d[1] && d[0]/3 == d[1]/3);
        require(assign(9*(d[0]/3) + 3 - d[0] - d[1], -1));
    }
    cin >> ws;
    require(cin.eof());
    visit(0, 0);
    require(accounted == (uint64_t(1) << 30));
    cerr << accounted << ' ' << passed << '\n';
}
