// Test rules unchanged by a rearrangement of the six places, or with
// all answers reversed by that rearrangement. The driver relabels and
// verifies the surviving assignments in Python.
#include <algorithm>
#include <string>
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


// Each permutation of the bells acts as a signed permutation of the
// independent binary choices. Packed lookup tables for groups of ten bits
// are equivalent to sending each bit to its listed destination.
using Bits = uint32_t;
struct Image {
    Bits table[3][1024]{}, flip = 0;
    Bits known[31]{};
    Bits get(Bits v) const {
        return flip ^ table[0][v & 1023] ^ table[1][v >> 10 & 1023] ^ table[2][v >> 20];
    }
} action[60];
int n, width, choice[30][5][2];
uint64_t survivors, classes;
bool normalize = true;

// At a node the high bits [d,n) have already been assigned.
// Their image may leave holes. Compare down to the first hole.
// Drop the node only if every completion has a smaller image.
bool canonical(int d, Bits v) {
    if (d && !normalize) return true;
    for (const auto& g : action) {
        Bits mask = g.known[d];
        if ((g.get(v) & mask) < (v & mask)) return false;
    }
    return true;
}

void visit(int d, Bits v) {
    if (d % 5 == 0 && !canonical(d, v)) return;
    if (!d) {
        unsigned fixed = 0;
        for (const auto& g : action) fixed += g.get(v) == v;
        require(fixed && 60 % fixed == 0);
        ++classes;
        survivors += 60 / fixed;
        cout << v << ' ' << 60 / fixed << '\n';
        return;
    }
    --d;
    auto size = trail.size(), before = edits.size();
    for (int answer : {0, 1}) {
        bool ok = true;
        for (int i = 0; i < width; ++i)
            if (!assign(choice[d][i][answer], 1)) { ok = false; break; }
        if (ok) visit(d, v | (Bits(answer) << d));
        while (edits.size() > before) {
            auto e = edits.back();
            edits.pop_back();
            rules[e.rule].remaining = e.before;
        }
        while (trail.size() > size) {
            assigned[trail.back()] = 0;
            trail.pop_back();
        }
    }
}

int main(int argc, char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    if (argc == 2 && string(argv[1]) == "--full") normalize = false;
    else require(argc == 1);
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
    for (int i = 0; i < 60; ++i) require(assign(read(), 1));
    n = read();
    require(n == 30 || n == 20 || n == 12);
    width = 60 / n;
    for (int j = 0; j < n; ++j) {
        for (int k = 0; k < width; ++k) {
            auto& d = choice[j][k];
            d[0] = read();
            d[1] = read();
            // Neither branch can use the omitted turn.
            require(d[0] != d[1] && d[0]/3 == d[1]/3);
            require(assign(9*(d[0]/3) + 3 - d[0] - d[1], -1));
        }
    }
    for (auto& g : action) {
        Bits bit[30], used = 0;
        for (int i = 0; i < n; ++i) {
            int dest = read(), flip = read();
            require(dest < n && flip < 2);
            bit[i] = Bits(1) << dest;
            require(!(used & bit[i]));
            used |= bit[i];
            if (flip) g.flip |= bit[i];
        }
        // At each depth only compare the leading contiguous block of
        // the image that is known on both sides.
        Bits mask = used;
        for (int d = 0; d <= n; ++d) {
            g.known[d] = mask;
            if (d < n) {
                int hole = max(d, int(countr_zero(bit[d])));
                mask &= ~((Bits(1) << (hole+1)) - 1);
            }
        }
        for (int i = 0; i < n; ++i)
            for (int v = 0; v < 1024; ++v)
                if ((v >> (i%10)) & 1) g.table[i/10][v] |= bit[i];
    }
    cin >> ws;
    require(cin.eof());
    visit(n, 0);
    cerr << survivors << ' ' << classes << '\n';
}
