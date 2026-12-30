// Tabulate the two first courses and count literal call disagreements.
// Read opening_calls.py's input. Compile with assertions, C++17 or later.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#ifdef ERIN_EMIT_WORDS
#include <cstdint>
#endif
#include <map>
#include <string>
using namespace std;

namespace {
constexpr int n = 834;
using Word = bitset<n>;
struct Tally {
    int count = 0, low = n+1, high = 0;
};
map<pair<string,string>,Tally> table;
struct Best {
    int distance = n+1, ties = 0;
    Word witness;
    void include(const Word &w, int d) {
        if (d < distance) {
            distance = d;
            witness = w;
            ties = 0;
        }
        if (d == distance) ++ties;
    }
};
struct Reference {
    int bobs;
    Word letters;
    Best best[2][2];
    void read() {
        string s;
        cin >> s;
        assert(cin && s.size() == n && s.find_first_not_of("PB") == string::npos);
        for (int i = 0; i < n; ++i) letters.set(i, s[i]=='B');
        bobs = letters.count();
    }
    void compare(int reverse, const Word &w, int cost) {
        int d = (w ^ letters).count();
        if (d == 0) return;
        best[reverse][0].include(w, d);
        if (cost == bobs) best[reverse][1].include(w, d);
    }
    void print() const {
        for (int r : {0,1}) for (int c : {0,1}) {
            const auto &a = best[r][c];
            assert(a.ties > 0);
            cout << "nearest " << bobs << ' ' << r << ' ' << c << ' '
                 << a.distance << ' ' << a.ties << ' ';
            for (int i = 0; i < n; ++i) cout << (a.witness[i] ? 'B' : 'P');
            cout << '\n';
        }
    }
};
Reference references[2];
int start, dest[n][2], call[n], contracted[60][2], next_free[60], total;

// A course of fourteen calling positions has a 14-bit code. A generation
// number means only the 59 full courses seen in this word are counted.
// Count the last course of eight as one further type.
struct Choice {
    int types = 61, ties = 0;
    Word witness;
    void include(int value, const Word &w) {
        if (value < types) {
            types = value;
            witness = w;
            ties = 0;
        }
        if (value == types) ++ties;
    }
};

Choice compact[2][n+1];
int stamp[1<<14];

int types(const Word &w, int serial) {
    int distinct = 1;
    for (int i = 0; i < 826; i += 14) {
        int x = 0;
        for (int k = 0; k < 14; ++k) x = 2*x+w[i+k];
        if (stamp[x] != serial) {
            ++distinct;
            stamp[x] = serial;
        }
    }
    return distinct;
}

void print_word(const Word &w) {
    for (int j = 0; j < n; ++j) cout << (w[j] ? 'B' : 'P');
    cout << '\n';
}

struct Split {
    Tally counts;
    Choice small;
    int optimal = 0;
    void add(int cost, int courses, const Word &w) {
        ++counts.count;
        counts.high = max(counts.high, cost);
        if (cost < counts.low) {
            counts.low = cost;
            small = Choice{};
            optimal = 0;
        }
        if (cost == counts.low) {
            ++optimal;
            small.include(courses, w);
        }
    }
};

// Replay the calls on the individual rows, independently of the
// enumeration by switches. See the four possible joins in splice-5002.md.
// The two with a closing plain have their first calls at 1734652 (bob)
// and 1734526 (plain) respectively. Check which of these is present.
struct Replay {
    int next[5040][2];
    int first, other, last;
    map<int,Split> cuts;

    Replay() {
        string r = "1234567";
        map<string,int> id;
        int count = 0;
        do {
            id[r] = count++;
        } while (next_permutation(r.begin(),r.end()));
        assert(count == 5040 && id.at("1234567") == 0);
        for (const auto &[row,i] : id) for (int c : {0,1}) {
            string s = row;
            for (int p : {c ? 5 : 7,3,1,3,1,3}) {
                for (int j = 0; j < 7; ) {
                    if (j == p-1) ++j;
                    else {
                        swap(s[j],s[j+1]);
                        j += 2;
                    }
                }
            }
            next[i][c] = id.at(s);
        }
        first = id.at("1734652");
        other = id.at("1734526");
        last = id.at("2351746");
    }

    void add(const Word &w, int cost, int courses) {
        int x = 0, length = -1;
        for (int j = 0; j < n-1; ++j) {
            int c = w[j];
            if (x == first) {
                assert(c && length < 0);
                length = 6*j+30;
            }
            assert(x != other || c);
            x = next[x][c];
        }
        assert(x == last && !w[n-1] && length > 0 && length < 5040);
        cuts[length].add(cost,courses,w);
    }

    void report() const {
        for (int d : {0,1}) for (int i = 0; i <= n; ++i) {
            const auto &v = compact[d][i];
            if (v.ties == 0) continue;
            cout << "short " << d << ' ' << i << ' ' << v.types << ' ' << v.ties << ' ';
            print_word(v.witness);
        }
        for (const auto &[length,v] : cuts) {
            const auto &a = v.counts;
            cout << "cuts " << length << ' ' << a.count << ' ' << a.low << ' '
                 << a.high << ' ' << v.optimal << ' ' << v.small.types << ' ';
            print_word(v.small.witness);
        }
    }
};
Replay replay;

void record() {
    Word f, r;
    int x = start, cost = 0;
    string first(14,'P'), reverse(14,'P');
    for (int j = 0; j < n; ++j) {
        int k = call[x];
        if (k) {
            ++cost;
            f.set(j);
            r.set(n-1-j);
            if (j < 14) first[j] = 'B';
            if (j >= n-14) reverse[n-1-j] = 'B';
        }
        x = dest[x][k];
        assert((x == start) == (j == n-1));
    }
    ++total;
#ifdef ERIN_EMIT_WORDS
    // Send the whole calling to calling_pairs.cpp, low bit first.
    uint64_t data[14]{};
    for (int i = 0; i < n; ++i)
        data[i/64] |= uint64_t(f[i]) << (i%64);
    cout.write(reinterpret_cast<char*>(data), sizeof(data));
    return;
#endif
    int courses = types(f,2*total);
    compact[0][cost].include(courses,f);
    compact[1][cost].include(types(r,2*total+1),r);
    replay.add(f,cost,courses);
    auto &t = table[{first,reverse}];
    ++t.count;
    t.low = min(t.low,cost);
    t.high = max(t.high,cost);
    for (auto &w : references) {
        w.compare(0, f, cost);
        w.compare(1, r, cost);
    }
}

void choose(int j) {
    if (j == 10) {
        int x = 0, size = 0;
        do {
            x = next_free[x];
            ++size;
        } while (x != 0);
        if (size == 60) record();
        return;
    }
    for (int v = 1; v <= 3; ++v) {
        for (int t = 0; t < 6; ++t) {
            int i = 6*j+t;
            call[i] = (v >> (t/3)) & 1;
            next_free[i] = contracted[i][call[i]];
        }
        choose(j+1);
    }
}

void graph(int mask) {
    int code;
    cin >> code >> start;
    assert(code == mask && start >= 0 && start < n);
    for (int x = 0; x < n; ++x) {
        cin >> dest[x][0] >> dest[x][1] >> call[x];
        assert(cin && (x < 60 ? call[x] == 2 : call[x] == 0 || call[x] == 1));
    }
    bool isolated = false;
    for (int k : {0,1}) {
        bool seen[n]{};
        for (const auto &d : dest) {
            assert(0 <= d[k] && d[k] < n && !seen[d[k]]);
            seen[d[k]] = true;
        }
        for (int i = 0; i < 60; i+=3) {
            array<int,3> p, b;
            for (int h = 0; h < 3; ++h) {
                p[h] = dest[i+h][0];
                b[h] = dest[i+h][1];
            }
            sort(p.begin(),p.end());
            sort(b.begin(),b.end());
            assert(p == b);
        }
        int reached = 0;
        for (int i = 0; i < 60; ++i) {
            int x = dest[i][k];
            while (x >= 60) {
                assert(dest[x][0] == dest[x][1]);
                ++reached;
                x = dest[x][0];
            }
            contracted[i][k] = x;
        }
        isolated |= reached != n-60;
    }
    if (!isolated) choose(0);
}
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);
    for (auto &a : references) a.read();
    for (int i = 0; i < 512; ++i) graph(i);
    assert(total == 2670882);
#ifdef ERIN_EMIT_WORDS
    cout.flush();
    assert(cout);
    return 0;
#endif
    for (auto &[pair, t] : table)
        cout << "opening " << pair.first << ' ' << pair.second << ' '
             << t.count << ' ' << t.low << ' ' << t.high << '\n';
    for (auto &a : references) a.print();
    replay.report();
}
