// Ring all the alternative rotations which close. See rotate-calls.md.
// Use opening_calls.cpp with ERIN_EMIT_WORDS to supply the binary file.
#ifdef NDEBUG
#error "Use assertions"
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
using namespace std;

namespace {
using Word = array<uint64_t, 14>;
constexpr int n = 834;
int nextrow[5040][2], last[5040][2], suffix[5040], seen[840];
bool can_cut[5040];
string name_of[5040];

void setup() {
    map<string, int> rows, ends;
    string a = "1234567";
    do {
        rows.emplace(a, int(rows.size()));
        ends.emplace(a.substr(3), int(ends.size()));
    } while (next_permutation(a.begin(), a.end()));
    assert(rows.size() == 5040 && rows.at("1234567") == 0 && ends.size() == 840);
    for (const auto &[r, i] : rows) {
        suffix[i] = ends.at(r.substr(3));
        name_of[i] = r;
        can_cut[i] =
            (r.substr(0, 3) == "123" || r.substr(0, 3) == "231" || r.substr(0, 3) == "312");
        for (int c : {0, 1}) {
            string t = r;
            int used = 0;
            for (int p : {c ? 5 : 7, 3, 1, 3, 1, 3}) {
                for (int k = 0; k < 7;) {
                    if (k == p - 1)
                        ++k;
                    else {
                        swap(t[k], t[k + 1]);
                        k += 2;
                    }
                }
                if (++used == 4)
                    last[i][c] = rows.at(t);
            }
            nextrow[i][c] = rows.at(t);
        }
    }
}

struct Best {
    int low = n + 1, ways = 0;
    void add(int x) {
        if (x < low) {
            ways = 0;
            low = x;
        }
        if (x == low)
            ++ways;
    }
};

Best best[475];
map<int, int> hist;
map<pair<int, string>, int> least;
int count_words, serial;
void test(const Word &w) {
    int row = 0, k = 0, start[10], c[2 * n], bobs = 0;
    ++count_words;
    ++serial;
    for (int i = 0; i < n; ++i) {
        c[i + n] = c[i] = (w[i / 64] >> (i % 64)) & 1;
        bobs += c[i];
        assert(seen[suffix[row]] != serial);
        seen[suffix[row]] = serial;
        if (i && can_cut[row]) {
            assert(k < 10);
            start[k++] = i;
        }
        if (i == n - 1)
            assert(last[row][c[i]] == 0);
        row = nextrow[row][c[i]];
    }
    assert(name_of[row] == "3124567" && k == 10 && bobs >= 393 && bobs <= 474 && bobs % 3 == 0);
    // Start from literal rounds at each cut, put the short group last.
    for (int i : start) {
        ++serial;
        row = 0;
        int repeats = 0;
        for (int j = i; j < i + n; ++j) {
            int u = suffix[row];
            if (seen[u] == serial) {
                assert(u != suffix[0]);
                ++repeats;
            }
            seen[u] = serial;
            if (j == i + n - 1)
                assert(last[row][c[j]] == 0);
            else
                row = nextrow[row][c[j]];
        }
        ++hist[repeats];
        best[bobs].add(repeats);
        if (repeats <= 3) {
            string ending;
            for (int j = i; j < i + 5; ++j)
                ending += "PB"[c[j]];
            ++least[{i, ending}];
        }
    }
}
} // namespace

int main(int argc, char **argv) {
    assert(argc == 2);
    setup();
    ifstream f(argv[1], ios::binary);
    assert(f);
    Word w;
    while (f.read(reinterpret_cast<char *>(&w), sizeof(w)))
        test(w);
    assert(f.eof() && f.gcount() == 0 && count_words == 2670882);
    cout << "words " << count_words << " other closures " << serial - count_words << '\n';
    for (int b = 393; b <= 474; b += 3)
        cout << "bobs " << b << ' ' << best[b].low << ' ' << best[b].ways << '\n';
    for (auto [z, count] : least)
        cout << "close " << z.first << ' ' << z.second << ' ' << count << '\n';
    for (auto [z, count] : hist)
        cout << "hist " << z << ' ' << count << '\n';
}
