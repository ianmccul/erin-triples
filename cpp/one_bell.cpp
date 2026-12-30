// Read one_bell.py's graph. Replay ALL callings in both directions from rounds.
// Assertions are part of the check. Use a C++17 or newer compiler.
#ifdef NDEBUG
#error "Assertions are needed"
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

namespace {
using U = uint64_t;
struct Step {
    uint16_t next, suffix;
    unsigned char fifth;
    bool finish;
};
Step step_table[5040][2];
int visited[2401], serial, nmin = 834, nmax;
constexpr int expected = 2670882 * 2;
vector<U> by_position, by_bob;
U power3[834], target;
bool query_bobs;
vector<int> query;
bool word[834];
int start, edge[834][2], fixed_call[834], target_free[60][2], next_free[60], letter[60];

string change(string s, int place) {
    for (int i = 0; i < 7; ) {
        if (i+1 == place) ++i;
        else {
            swap(s[i], s[i+1]);
            i += 2;
        }
    }
    return s;
}

void prepare() {
    power3[0] = 1;
    for (int i = 1; i < 834; ++i) power3[i] = power3[i-1]*3;
    map<string, int> index;
    string row = "1234567";
    int n = 0;
    do { index.emplace(row, n++); } while (next_permutation(row.begin(), row.end()));
    assert(n == 5040 && index.at("1234567") == 0);
    for (const auto& [r, code] : index) {
        for (int bob : {0,1}) {
            auto& s = step_table[code][bob];
            string t = change(r, bob ? 5 : 7);
            s.suffix = 0;
            for (int j = 3; j < 7; ++j) s.suffix = 7*s.suffix + (t[j]-'1');
            s.fifth = t[4]-'1';
            if (bob) assert(t[4] == r[4]);
            for (int p : {3,1,3}) t = change(t, p);
            s.finish = (t == "1234567");
            s.next = index.at(change(change(t, 1), 3));
        }
    }
}

void replay(bool reverse) {
    ++serial;
    int row = 0, b = 0;
    U pos[7]{}, ord[7]{};
    int length[7]{};
    bool finish = false;
    for (int i = 0; i < 834; ++i) {
        bool bob = word[reverse ? 833-i : i];
        const auto& step = step_table[row][bob];
        // At odd rows after the calls, equal suffixes mean equal sixes.
        assert(visited[step.suffix] != serial);
        visited[step.suffix] = serial;
        if (bob) {
            int x = step.fifth;
            pos[x] += power3[i];
            ord[x] += power3[b++];
            ++length[x];
        }
        row = step.next;
        finish = step.finish;
    }
    assert(finish && b >= 393 && b <= 474 && b%3 == 0);
    for (int x = 0; x < 7; ++x) {
        by_position.push_back(pos[x]);
        by_bob.push_back(ord[x]);
        nmin = min(nmin, length[x]);
        nmax = max(nmax, length[x]);
        if ((query_bobs ? ord[x] : pos[x]) != target) continue;
        // For identification also compare the actual numbers.
        string w;
        vector<int> found;
        int r = 0, k = 0;
        for (int j = 0; j < 834; ++j) {
            bool c = word[reverse ? 833-j : j];
            w += c ? 'B' : 'P';
            const auto& s = step_table[r][c];
            if (c) {
                ++k;
                if (s.fifth == x) found.push_back(query_bobs ? k : j+1);
            }
            r = s.next;
        }
        if (found == query)
            cout << "match " << x+1 << (reverse ? " reverse " : " forward ") << b << ' ' << w << '\n';
    }
}

void expand() {
    int at = start;
    for (int i = 0; i < 834; ++i) {
        int call = at < 60 ? letter[at] : fixed_call[at];
        word[i] = call;
        at = edge[at][call];
        assert((at == start) == (i == 833));
    }
    assert(!word[0] && !word[833]);
    replay(false);
    replay(true);
}

void visit(int pair) {
    if (pair == 10) {
        int u = 0, size = 0;
        do {
            u = next_free[u];
            ++size;
        } while (u);
        if (size == 60) expand();
        return;
    }
    // The two Q-sets on the same 32 have settings BP, PB, BB.
    for (int v : {1,2,3}) {
        for (int j = 0; j < 6; ++j) {
            int i = pair*6+j;
            letter[i] = (v >> (j/3)) & 1;
            next_free[i] = target_free[i][letter[i]];
        }
        visit(pair+1);
    }
}

void take_graph(int mask) {
    int label;
    cin >> label >> start;
    assert(cin && label == mask && start >= 0 && start < 834);
    for (int i = 0; i < 834; ++i) {
        cin >> edge[i][0] >> edge[i][1] >> fixed_call[i];
        for (int j : edge[i]) assert(cin && j >= 0 && j < 834);
        if (i < 60) assert(fixed_call[i] == 2);
        else assert(edge[i][0] == edge[i][1] && (fixed_call[i] == 0 || fixed_call[i] == 1));
    }
    bool all = true;
    for (int b : {0,1}) {
        bool seen[834]{};
        for (int i = 0; i < 834; ++i) {
            assert(!seen[edge[i][b]]);
            seen[edge[i][b]] = true;
        }
        int covered = 0;
        for (int i = 0; i < 60; ++i) {
            int j = edge[i][b];
            while (j >= 60) {
                ++covered;
                j = edge[j][0];
            }
            target_free[i][b] = j;
        }
        if (covered < 774) all = false;
    }
    // Each B triple permutes its own three P destinations.
    for (int i = 0; i < 60; i += 3) {
        array<int,3> p, b;
        for (int j = 0; j < 3; ++j) {
            p[j] = edge[i+j][0];
            b[j] = edge[i+j][1];
        }
        sort(p.begin(), p.end());
        sort(b.begin(), b.end());
        assert(p == b);
    }
    if (all) visit(0);
}

void check(vector<U>& values, const char *label) {
    sort(values.begin(), values.end());
    assert(values.size() == 7*expected);
    // Equal lists necessarily have equal sums, even with wraparound.
    // Distinct sums prove distinct lists with no probabilistic assumption.
    assert(adjacent_find(values.begin(), values.end()) == values.end());
    cout << values.size() << " distinct lists by " << label << '\n';
}
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);
    prepare();
    int n;
    cin >> query_bobs >> n;
    assert(cin && n > 0 && n <= 834);
    for (int j = 0, x; j < n; ++j) {
        cin >> x;
        assert(cin && 1 <= x && x <= 834);
        query.push_back(x);
        target += power3[x-1];
    }
    by_position.reserve(7*expected);
    by_bob.reserve(7*expected);
    for (int i = 0; i < 512; ++i) take_graph(i);
    assert(serial == expected);
    cout << serial << " callings, " << nmin << " to " << nmax << " fifths per bell\n";
    check(by_position, "calling position");
    check(by_bob, "bob number");
}
