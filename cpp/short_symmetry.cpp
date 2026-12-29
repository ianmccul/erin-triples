// Partial symmetries of 833 ordinary Erin sixes. See short-symmetry.md.
// The six omitted labels and the label at rounds break up an action on
// 840 labels into cycles and paths. Only the paths affect the difference
// between the balance equations. Input and checking in short_symmetry.py.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

namespace {
using U = uint64_t;
int start, after, holes[184][7], rev[184], a[2520], b[2520], image_row[2520];
bool absent[184][840], valid[840];
string row[2520];
unordered_map<string,int> id;
U price[840], cost[2520], short0, short1;
vector<int> orbit[840];
int unbroken, survivors;

void read_data() {
    mt19937_64 generator(873423);
    cin >> start >> after;
    for (auto& x : price) x = generator();
    for (int r = 0; r < 2520; ++r) {
        cin >> row[r] >> a[r] >> b[r];
        id[row[r]] = r;
        cost[r] = price[a[r]] - price[b[r]];
    }
    short0 = price[a[start]] - price[b[after]];
    for (int j = 0; j < 184; ++j) {
        cin >> rev[j];
        holes[j][0] = start/3;
        for (int l = 1; l < 7; ++l) cin >> holes[j][l];
        for (int s : holes[j]) absent[j][s] = true;
    }
    assert(cin && id.size() == 2520);
}

void prepare(const string& g, bool odd) {
    for (int i = 0; i < 2520; ++i) {
        string v = row[i];
        if (odd) {
            swap(v[1],v[2]); swap(v[3],v[4]); swap(v[5],v[6]);
        }
        for (auto& c : v) c = g[c-'1'];
        image_row[i] = id.at(v);
    }
    int from = image_row[odd ? after : start], to = image_row[odd ? start : after];
    short1 = price[a[from]] - price[b[to]];
    bool seen[840]{};
    for (int s = 0; s < 840; ++s) {
        orbit[s].clear();
        valid[s] = false;
        assert(image_row[3*s]/3 == image_row[3*s+1]/3 &&
               image_row[3*s]/3 == image_row[3*s+2]/3);
        if (seen[s]) continue;
        int t = s;
        do {
            assert(!seen[t]);
            seen[t] = true;
            orbit[s].push_back(t);
            t = image_row[3*t]/3;
        } while (t != s);
        for (int i = 0; i < 3; ++i) {
            int r = 3*s+i;
            for (size_t k = 0; k < orbit[s].size(); ++k) r = image_row[r];
            if (r == 3*s+i) valid[s] = true;
        }
    }
}

struct Path {
    int first[3], next_hole[3];
    U value[3];
};

void solve(int m, const string& g, bool odd) {
    auto dead = absent[m];
    for (int s = 0; s < 840; ++s) if (!orbit[s].empty() && !valid[s]) {
        bool broken = false;
        for (int v : orbit[s]) broken |= dead[v];
        if (!broken) return;
    }
    ++unbroken;
    Path d[7];
    int n = 0;
    for (int s : holes[m]) {
        int t = image_row[3*s]/3;
        if (dead[t]) continue;
        auto& p = d[n++];
        for (int i = 0; i < 3; ++i) {
            int r = p.first[i] = 3*t+i;
            do r = image_row[r]; while (!dead[r/3]);
            p.next_hole[i] = r;
            p.value[i] = cost[p.first[i]] - cost[r];
        }
    }
    U sums[2187]{};
    int k = 1;
    for (int i = 0; i < n; ++i) {
        for (int u = 0; u < k; ++u) {
            sums[2*k+u] = sums[u] + d[i].value[2];
            sums[k+u] = sums[u] + d[i].value[1];
            sums[u] += d[i].value[0];
        }
        k *= 3;
    }
    for (int code = 0; code < k; ++code) {
        // A single linear combination modulo 2^64 is a necessary test.
        // Check every surviving combination over the integers as well.
        if (sums[code] != short1-short0) continue;
        int delta[840]{};
        ++delta[a[start]]; --delta[b[after]];
        --delta[a[image_row[odd ? after : start]]];
        ++delta[b[image_row[odd ? start : after]]];
        int t = code;
        vector<int> rows;
        for (int i = 0; i < n; ++i) {
            int r = d[i].first[t%3], z = d[i].next_hole[t%3];
            ++delta[a[r]]; --delta[b[r]];
            --delta[a[z]]; ++delta[b[z]];
            do { rows.push_back(r); r = image_row[r]; } while (r != z);
            t /= 3;
        }
        if (any_of(begin(delta), end(delta), [](int x) { return x != 0; })) continue;
        cout << m << ' ' << g;
        for (int r : rows) cout << ' ' << r;
        cout << '\n';
        ++survivors;
    }
}
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_data();
    string g;
    int odd, actions = 0;
    while (cin >> g >> odd) {
        if (g == "1234567") continue;
        ++actions;
        prepare(g, odd);
        for (int j = 0; j < 184; ++j) if (j < rev[j]) solve(j, g, odd);
    }
    assert(cin.eof() && actions == 5039);
    cerr << actions << ' ' << unbroken << ' ' << survivors << '\n';
}
