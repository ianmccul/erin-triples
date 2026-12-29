// Two 1,260s in bobs-only Erin Triples. See four-quarters.md.
// Compile with assertions and C++20. Standard output lists the exceptional
// disjoint pairs. A second checker tests their complements in Python.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

namespace {
using Index = uint16_t;
using Count = uint64_t;
constexpr int Rows = 2520, Labels = 5040, Suffixes = 840;
constexpr int Block = 210, MaxPart = 42, Short = 168;
constexpr int Width = 3;
string label[Labels], suffix[Suffixes];
map<string, int> number;
Index mul[Labels][Labels], inverse[Labels], order[Rows];
Index action[Labels][Suffixes], slot[Rows], next_row[Rows][2], prev_row[Rows][2];
// For a part end g, an orbit of length less than ord(g) cannot be used.
Index least[Rows][Suffixes];

string put(const string &g, string r) {
    for (char &c : r)
        c = g[c - '1'];
    return r;
}
int compose(int a, int b) {
    return mul[a][b];
}
int conjugate(int by, int g) {
    return compose(compose(by, g), inverse[by]);
}

void init() {
    constexpr int Base7 = 823543;
    vector<Index> index(Base7);
    map<string, int> index4;
    string r = "1234567";
    int used[2] = {0, Rows};
    do {
        int odd = 0;
        for (int i = 0; i < 7; i++)
            for (int j = 0; j < i; j++)
                odd ^= (r[j] > r[i]);
        int id = used[odd]++;
        number.emplace(r, id);
        label[id] = r;
        int k = 0;
        for (char c : r)
            k = 7 * k + c - '1';
        index[k] = id;
        if (!odd) {
            string s = r.substr(3);
            int key = index4.emplace(s, index4.size()).first->second;
            slot[id] = key;
            suffix[key] = s;
        }
    } while (next_permutation(r.begin(), r.end()));
    assert(used[0] == Rows && used[1] == Labels && index4.size() == Suffixes);
    for (int i = 0; i < Labels; i++) {
        string inv = "1234567";
        for (int j = 0; j < 7; j++)
            inv[label[i][j] - '1'] = char('1' + j);
        inverse[i] = number.at(inv);
        for (int j = 0; j < Labels; j++) {
            int k = 0;
            for (char c : label[j])
                k = 7 * k + label[i][c - '1'] - '1';
            mul[i][j] = index[k];
        }
        for (int j = 0; j < Suffixes; j++) {
            string s = put(label[i], suffix[j]);
            if (i >= Rows) {
                // An odd relabelling also reverses the six.
                swap(s[0], s[1]);
                swap(s[2], s[3]);
            }
            action[i][j] = index4.at(s);
        }
    }
    for (int i = 0; i < Rows; i++) {
        int end = 0;
        do {
            end = compose(i, end);
            ++order[i];
        } while (end);
        assert(order[i] <= 7);
        next_row[i][0] = compose(i, number.at("3152467")); // bob
        next_row[i][1] = compose(i, number.at("3152746")); // plain
        for (int c = 0; c < 2; c++)
            prev_row[next_row[i][c]][c] = i;
        if (order[i] < 5)
            continue;
        for (int j = 0; j < Suffixes; j++) {
            int s = j, z = j, len = 0;
            do {
                ++len;
                s = action[i][s];
                z = min(z, s);
            } while (s != j);
            least[i][j] = (len == order[i] ? z : Suffixes);
        }
    }
}

struct Mask {
    array<uint64_t, Width> bits{};
    void insert(int i) { bits[i / 64] |= uint64_t(1) << (i % 64); }
    void erase(int i) { bits[i / 64] &= ~(uint64_t(1) << (i % 64)); }
    bool has(int i) const { return bits[i / 64] >> (i % 64) & 1; }
    void include(const Mask &b) {
        for (int i = 0; i < Width; i++)
            bits[i] |= b.bits[i];
    }
    void exclude(const Mask &b) {
        for (int i = 0; i < Width; i++)
            bits[i] &= ~b.bits[i];
    }
    int size() const { return popcount(bits[0]) + popcount(bits[1]) + popcount(bits[2]); }
};

// Each cyclic group acts on rows and on suffixes. Only full suffix
// orbits are legal, and each such orbit offers three choices of start.
struct Quotient {
    int gen, d, m, count = 0;
    vector<int> group, normal;
    int orbit[Suffixes], rep[Short], row[Short][3]{}, change[Rows]{};
    int nb[Short][3][4]{};
    Mask full;

    explicit Quotient(string g) {
        gen = number.at(g);
        d = order[gen];
        m = Block / d;
        for (int x = 0; group.empty() || x; x = compose(gen, x))
            group.push_back(x);
        for (int a = 0; a < Labels; a++) {
            for (int x : group)
                if (order[x] == d)
                    change[conjugate(inverse[a], x)] = a;
            if (contains(conjugate(a, gen)))
                normal.push_back(a);
        }
        fill_n(orbit, Suffixes, Short);
        for (int s = 0; s < Suffixes; s++)
            if (least[gen][s] == s) {
                rep[count] = s;
                for (int q : group)
                    orbit[action[q][s]] = count;
                full.insert(count++);
            }
        assert(count == (d == 6 ? 136 : Suffixes / d));
        int n[Short]{};
        for (int i = 0; i < Rows; i++) {
            int j = orbit[slot[i]];
            if (j != Short && slot[i] == rep[j]) {
                assert(n[j] < 3);
                row[j][n[j]++] = i;
            }
        }
        for (int j = 0; j < count; j++) {
            assert(n[j] == 3);
            for (int k = 0; k < 3; k++)
                for (int c = 0; c < 2; c++) {
                    int u = row[j][k];
                    nb[j][k][c] = orbit[slot[next_row[u][c]]];
                    nb[j][k][c + 2] = orbit[slot[prev_row[u][c]]];
                }
        }
    }
    bool contains(int r) const { return find(group.begin(), group.end(), r) != group.end(); }

    // A used orbit needs a choice of start admitting both an incoming
    // and an outgoing arc. A deletion can only invalidate more choices.
    bool trim(Mask &available) const {
        int n = available.size();
        if (n < m)
            return false;
        bool changed = true;
        while (changed) {
            changed = false;
            for (int w = 0; w < Width; w++) {
                for (auto left = available.bits[w]; left; left &= left - 1) {
                    int i = 64 * w + countr_zero(left);
                    bool good = false;
                    for (const auto &a : nb[i]) {
                        if ((available.has(a[0]) || available.has(a[1])) &&
                            (available.has(a[2]) || available.has(a[3]))) {
                            good = true;
                            break;
                        }
                    }
                    if (!good) {
                        changed = true;
                        available.erase(i);
                        if (--n < m)
                            return false;
                    }
                }
            }
        }
        return true;
    }
};

struct Placement {
    int perm;
    Mask clash[Short];
};

struct Pairs {
    const Quotient &a, &b;
    vector<Placement> maps;
    Count tests = 0, enough = 0, survive = 0, nodes = 0, hits = 0;
    bool allowed[Short + 1]{}, end[Rows]{};
    int head, low, transport;
    string first, second;

    Pairs(const Quotient &A, const Quotient &B) : a(A), b(B) {
        // Representatives for N(B) \ S7 / A. The second block is
        // searched in all orientations, including reversed callings.
        bool seen[Labels]{};
        for (int v = 0; v < Labels; v++)
            if (!seen[v]) {
                for (int n : b.normal)
                    for (int h : a.group)
                        seen[compose(n, compose(v, h))] = true;
                int k = conjugate(v, a.gen);
                if (a.d == b.d && b.contains(a.d == 6 ? compose(k, k) : k))
                    continue;
                Placement &p = maps.emplace_back();
                p.perm = v;
                for (int i = 0; i < a.count; i++)
                    for (int h : a.group) {
                        int s = action[v][action[h][a.rep[i]]];
                        if (b.orbit[s] != Short)
                            p.clash[i].insert(b.orbit[s]);
                    }
            }
    }

    void extend(int v, int n) {
        ++nodes;
        if (n == b.m) {
            if (end[v]) {
                ++hits;
                // The first starts at rounds, then apply transport
                // including reversal when odd. The second starts at head.
                cout << first << " " << label[transport] << " " << second << " " << label[head]
                     << "\n";
            }
            return;
        }
        int j = b.orbit[slot[v]];
        if (j <= low || !allowed[j])
            return;
        allowed[j] = false;
        for (int c = 0; c < 2; c++) {
            second[n] = "BP"[c];
            extend(next_row[v][c], n + 1);
        }
        allowed[j] = true;
    }

    void search(const Mask &free) {
        second.resize(b.m);
        for (int j = 0; j < Short; j++)
            allowed[j] = free.has(j);
        for (low = 0; low < b.count; low++)
            if (allowed[low]) {
                for (int v : b.row[low]) {
                    head = v;
                    for (int h : b.group)
                        if (order[h] == b.d)
                            end[compose(h, v)] = true;
                    for (int c = 0; c < 2; c++) {
                        second[0] = "BP"[c];
                        extend(next_row[v][c], 1);
                    }
                    for (int h : b.group)
                        end[compose(h, v)] = false;
                }
            }
    }

    void test(int g, const int *path, const int *word) {
        int q = a.change[g];
        assert(a.contains(conjugate(q, g)));
        int which[MaxPart];
        for (int i = 0; i < a.m; i++) {
            which[i] = a.orbit[action[q][path[i + 1]]];
            assert(which[i] != Short);
        }
        for (const Placement &p : maps) {
            ++tests;
            Mask used;
            for (int i = 0; i < a.m; i++)
                used.include(p.clash[which[i]]);
            if (used.size() > b.count - b.m)
                continue;
            ++enough;
            Mask free = b.full;
            free.exclude(used);
            if (!b.trim(free))
                continue;
            ++survive;
            transport = compose(p.perm, q);
            first.clear();
            for (int i = 1; i <= a.m; i++)
                first.push_back("BP"[word[i]]);
            search(free);
        }
    }
    void report() const {
        cerr << "Orders " << a.d << " " << b.d << " placements " << maps.size() << " tests "
             << tests << " enough " << enough << " trimmed " << survive << " nodes " << nodes
             << " pairs " << hits << "\n";
    }
};

struct Words {
    int m, word[MaxPart + 1]{}, path[MaxPart + 1]{};
    bool busy[Suffixes]{};
    Count seen[Suffixes + 1]{}, primitive = 0, true_words = 0, kept = 0;
    vector<Pairs *> scans;

    explicit Words(vector<Pairs *> list) : m(list.at(0)->a.m), scans(list) {
        for (auto p : scans)
            assert(p->a.m == m);
    }
    bool canonical() const {
        // The word is least among its rotations. Could a rotation of
        // the reverse precede it? It would begin B after a P.
        for (int i = 1; i <= m; i++) {
            if (word[i] || !word[i % m + 1])
                continue;
            for (int j = 1, k = i; j <= m; j++, k = (k == 1 ? m : k - 1)) {
                if (word[k] != word[j]) {
                    if (word[k] < word[j])
                        return false;
                    break;
                }
            }
        }
        return true;
    }
    void check(int g) {
        if (order[g] * m != Block)
            return;
        ++primitive;
        seen[Suffixes] = primitive;
        for (int j = 1; j <= m; j++) {
            auto &tag = seen[least[g][path[j]]];
            if (tag == primitive)
                return;
            tag = primitive;
        }
        ++true_words;
        if (!canonical())
            return;
        ++kept;
        for (Pairs *p : scans)
            p->test(g, path, word);
    }
    void generate(int i, int period, int v) {
        int s = slot[v];
        if (busy[s])
            return;
        path[i] = s;
        int lower = word[i - period];
        if (i == m) {
            // Only a strict increase at the last letter has period m.
            if (!lower) {
                word[i] = 1;
                check(next_row[v][1]);
            }
            return;
        }
        busy[s] = true;
        if (!lower) {
            word[i] = 0;
            generate(i + 1, period, next_row[v][0]);
        }
        word[i] = 1;
        generate(i + 1, lower ? period : i, next_row[v][1]);
        busy[s] = false;
    }
    void run() {
        word[1] = 0;
        path[1] = slot[0];
        busy[path[1]] = true;
        generate(2, 1, next_row[0][0]);
        cerr << "Period " << m << " true rotations " << true_words << " up to reversal " << kept
             << "\n";
        for (auto p : scans)
            p->report();
    }
};
} // namespace

int main(int argc, char **argv) {
#ifdef NDEBUG
    cerr << "Keep assertions enabled\n";
    return 1;
#endif
    if (argc > 2 || (argc == 2 && string(argv[1]) != "--full")) {
        cerr << "Usage: quarter-search [--full]\n";
        return 1;
    }
    ios::sync_with_stdio(false);
    init();
    Quotient q5("2345167"), q6("2315476"), q7("2345671");
    Pairs p77(q7, q7), p76(q7, q6), p75(q7, q5), p66(q6, q6), p65(q6, q5), p55(q5, q5);
    Words({&p77, &p76, &p75}).run();
    Words({&p66, &p65}).run();
    if (argc == 2)
        Words({&p55}).run();
}
