// A gap between two true cuts that have the same order of the front
// three. Every non-pure label must bring its two partners. We do not
// require a choice of omission list, or even a second passage.
// g++ -std=c++20 -O3 -march=native whole_passage.cpp -o whole
// ./whole length [part parts]
#ifdef NDEBUG
#error "Use assertions"
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>

namespace {
using namespace std;
struct Cell {
    uint16_t next[2], label;
    int16_t group; // -1 for rows starting 123; -2 for other pure labels
};
Cell row[2520];
string name[2520];
uint8_t used[840], touched[272];
uint64_t visits, hits;
char word[835];
int limit, part, parts = 1;

string turn(string s) {
    for (char &v : s)
        if (v <= '3')
            v = "312"[v-'1'];
    return s;
}
string step(const string &r, int bob) {
    string v;
    for (char i : string(bob ? "2415367" : "2416375"))
        v += r[i-'1'];
    return v;
}

void initialize() {
    map<string, int> ids, labels, groups;
    name[0] = "1234567";
    ids.emplace(name[0], 0);
    // Build the accessible rows once, in increasing distance from rounds.
    for (int i = 0; i < int(ids.size()); ++i) {
        const string &r = name[i];
        Cell &v = row[i];
        for (int c = 0; c < 2; ++c) {
            string s = step(r, c);
            auto [it, fresh] = ids.emplace(s, ids.size());
            assert(ids.size() <= 2520);
            v.next[c] = it->second;
            if (fresh)
                name[it->second] = s;
        }
        string s = r.substr(3);
        v.label = labels.emplace(s, labels.size()).first->second;
        if (s == turn(s)) {
            v.group = r.substr(0, 3) == "123" ? -1 : -2;
        } else {
            string base = min({s, turn(s), turn(turn(s))});
            v.group = groups.emplace(base, groups.size()).first->second;
        }
    }
    assert(ids.size() == 2520 && groups.size() == 272 && labels.size() == 840);
    assert(name[row[0].next[0]] == "2416375" && name[row[0].next[1]] == "2415367");
}

template<bool prefix>
void walk(int at, int n, int cost, int index) {
    const Cell &v = row[at];
    if (used[v.label])
        return;
    ++visits;
    if (v.group < 0) {
        if (v.group == -1 && cost == n && n &&
            (!prefix || (index << (8-n)) % parts == part)) {
            ++hits;
            cout << "path " << n << ' ' << name[at] << ' ' << string(word, n) << '\n';
        }
        if (++cost > limit)
            return;
    } else {
        if (!touched[v.group] && (cost += 3) > limit)
            return;
        ++touched[v.group];
    }
    used[v.label] = 1;
    for (int c = 0; c < 2; ++c) {
        word[n] = "PB"[c];
        if constexpr (prefix) {
            int j = index * 2 + c;
            if (n < 7)
                walk<true>(v.next[c], n+1, cost, j);
            else if (j % parts == part)
                walk<false>(v.next[c], n+1, cost, 0);
        } else {
            walk<false>(v.next[c], n+1, cost, 0);
        }
    }
    used[v.label] = 0;
    if (v.group >= 0)
        --touched[v.group];
}
}

int main(int argc, char **argv) {
    assert(argc == 2 || argc == 4);
    limit = stoi(argv[1]);
    if (argc == 4) {
        part = stoi(argv[2]);
        parts = stoi(argv[3]);
    }
    assert(1 <= limit && limit <= 834 && 0 <= part && part < parts && parts <= 256);
    initialize();
    walk<true>(0, 0, 0, 0);
    cout << "done " << limit << ' ' << part << ' ' << parts << ' ' << visits
         << ' ' << hits << endl;
}
