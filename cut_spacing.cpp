// Find all possible short passages between two true cuts of a 5,002.
// Only necessary conditions on the longer passage are used.
// g++ -O3 -march=native -std=c++20 cut_spacing.cpp -o spacing
// ./spacing length [part parts] [--simple] < lists
// With --simple, use only the number of labels touched up to rotation.
// With multiple parts, allocate by the first eight letters.
#ifdef NDEBUG
#error "Enable assertions"
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>

namespace {
using namespace std;
constexpr int n_labels = 840, n_orbits = 296, n_lists = 184;
struct Node {
    int next[2], label, group, exponent;
};
Node row[5040];
string name[5040];
map<string, int> label;
int group_of[n_labels], order[n_orbits], once[n_labels], twice[n_labels];
array<int, 6> missing[n_lists];
vector<int> classes[2][n_labels];

void setup() {
    map<string, int> rows, groups;
    string r = "1234567";
    do {
        rows.emplace(r, rows.size());
        label.emplace(r.substr(3), label.size());
    } while (next_permutation(r.begin(), r.end()));
    assert(rows.size() == 5040 && label.size() == n_labels);
    for (const auto &[s, i] : label) {
        auto roll = [](string t) {
            for (char &c : t)
                if (c < '4')
                    c = "312"[c - '1'];
            return t;
        };
        string u = roll(s), v = roll(u);
        assert(roll(v) == s);
        once[i] = label.at(u);
        twice[i] = label.at(v);
        auto it = groups.emplace(min({s, u, v}), groups.size()).first;
        group_of[i] = it->second;
        order[it->second]++;
    }
    assert(groups.size() == n_orbits);
    for (auto n : order)
        assert(n == 1 || n == 3);
    for (const auto &[s, i] : rows) {
        Node &v = row[i];
        name[i] = s;
        for (int c = 0; c < 2; ++c) {
            // Ring the letter and all five following internal changes.
            string t = s;
            for (int p : {c ? 5 : 7, 3, 1, 3, 1, 3})
                for (int k = 0; k < 7;) {
                    if (k == p - 1) {
                        ++k;
                    } else {
                        swap(t[k], t[k + 1]);
                        k += 2;
                    }
                }
            v.next[c] = rows.at(t);
        }
        v.label = label.at(s.substr(3));
        v.group = group_of[v.label];
        string front = s.substr(0, 3);
        v.exponent = (front == "123" ? 0 : front == "312" ? 1 : front == "231" ? 2 : -1);
    }
    assert(name[0] == "1234567" && name[row[0].next[0]] == "2416375" &&
           name[row[0].next[1]] == "2415367");
    for (int i = 0; i < n_lists; ++i) {
        bool seen[n_orbits]{};
        int full = 0;
        for (int &x : missing[i]) {
            string s;
            cin >> s;
            assert(cin && s != "4567");
            x = label.at(s);
            assert(!seen[group_of[x]]);
            seen[group_of[x]] = true;
            if (once[x] != x) {
                // For exponent 1 either companion may be the first
                // member visited. For exponent 2 only T^2 x may occur.
                classes[0][once[x]].push_back(i);
                classes[0][twice[x]].push_back(i);
                classes[1][twice[x]].push_back(i);
                ++full;
            }
        }
        assert(full == 5);
    }
    string extra;
    assert(!(cin >> extra));
}

int limit, part, parts = 1;
uint64_t visited, closed, tested, matches;
unsigned char used[n_labels], frequency[n_orbits];
int touches[2][n_lists];
char word[835];

void check(int end, int n, int cost) {
    ++closed;
    int a = row[end].exponent;
    // In each of the five partial orbits 0, 2 or 1 members must be
    // present when a is 0, 1 or 2. So the cost exceeds n by 0, 5 or 10.
    if (cost != n + 5 * a)
        return;
    ++tested;
    for (int k = 0; k < n_lists; ++k) {
        bool ok = true;
        for (int x : missing[k]) {
            if (x == row[end].label || used[x] ||
                (once[x] != x && (used[once[x]] != (a == 1) || used[twice[x]] != (a != 0)))) {
                ok = false;
                break;
            }
        }
        if (ok) {
            // The partial orbits account for the entire excess cost.
            // Every other touched orbit is therefore complete.
            cout << "path " << n << " " << name[end] << " " << k << " " << string(word, n)
                 << '\n';
            ++matches;
        }
    }
}

template<bool fast>
void extend(int u, int n, int cost, int first, int best1, int best2) {
    const Node &v = row[u];
    int s = v.label;
    if (used[s])
        return; // includes the boundary at the next cut
    ++visited;
    if (n && v.exponent >= 0 && (n >= 8 || (first << (8 - n)) % parts == part))
        check(u, n, cost);
    if (n == limit)
        return;
    int g = v.group;
    if (!frequency[g])
        cost += order[g];
    if (cost > limit + 10)
        return;
    bool fresh = !frequency[g] && order[g] == 3;
    if constexpr (fast) {
        if (fresh) {
            for (int k : classes[0][s])
                best1 = max(best1, ++touches[0][k]);
            for (int k : classes[1][s])
                best2 = max(best2, ++touches[1][k]);
        }
    }
    // For a candidate with c special triples already touched,
    // provisionally charge 3 per touched triple, remove 3c,
    // then charge 10 or 5 in total for all five special triples.
    // The two maxima ignore some conflicts and give lower bounds.
    if (!fast || cost <= limit || cost + 10 - 3 * best1 <= limit ||
        cost + 5 - 3 * best2 <= limit) {
        used[s] = 1;
        ++frequency[g];
        for (int b = 0; b < 2; ++b) {
            word[n] = "PB"[b];
            int j = n < 8 ? 2 * first + b : first;
            if (n != 7 || j % parts == part)
                extend<fast>(v.next[b], n + 1, cost, j, best1, best2);
        }
        --frequency[g];
        used[s] = 0;
    }
    if constexpr (fast) {
        if (fresh) {
            for (int k : classes[0][s])
                --touches[0][k];
            for (int k : classes[1][s])
                --touches[1][k];
        }
    }
}
} // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    bool simple = argc > 1 && string(argv[argc - 1]) == "--simple";
    if (simple)
        --argc;
    assert(argc == 2 || argc == 4);
    limit = stoi(argv[1]);
    if (argc == 4) {
        part = stoi(argv[2]);
        parts = stoi(argv[3]);
    }
    assert(1 <= limit && limit <= 417 && 0 <= part && part < parts && parts <= 256);
    setup();
    if (simple)
        extend<false>(0, 0, 0, 0, 0, 0);
    else
        extend<true>(0, 0, 0, 0, 0, 0);
    cout << "done " << limit << " " << part << " " << parts << " " << simple << " " << visited
         << " " << closed << " " << tested << " " << matches << endl;
}
