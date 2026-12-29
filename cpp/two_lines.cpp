// Recover a true 5002 of Erin Triples given the work of two bells.
// Input lines contain an identifier and 834 plain or bob letters.
// Compile with a C++20 compiler. See two-lines.md.
#ifdef NDEBUG
#error "Compile with assertions enabled"
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <string>
#include <vector>

using namespace std;

namespace {
constexpr int G = 60;              // Even renamings fixing the two bells
constexpr int maxPieces = 256;     // Checked on every input
constexpr int suffixSpace = 2401;  // Four base-7 digits
constexpr int length = 834;
const string rounds = "1234567";
using Mask = uint64_t;
using Perm = array<int, G>;
constexpr Mask full = (Mask(1) << G) - 1;
Mask bit(int x) {
    assert(x >= 0 && x < G);
    return Mask(1) << x;
}

string applyName(const string &g, string r) {
    for (char &x : r)
        x = g[x-'1'];
    return r;
}

void step(string &r, int place) {
    for (int i = 0; i < 7;) {
        if (i == place-1)
            i++;
        else {
            swap(r[i], r[i+1]);
            i += 2;
        }
    }
}

// The starts immediately AFTER the 834 calls, the last one being
// 3215476. These rows are all odd. Their ordered suffixes therefore
// identify their six classes without a change of convention.
vector<string> points(const string &word) {
    assert(word.size() == length);
    string r = rounds;
    vector<string> rows;
    for (int i = 0; i < length; i++) {
        if (i)
            for (int p : {3,1,3,1,3})
                step(r,p);
        assert(word[i] == 'P' || word[i] == 'B');
        step(r,word[i]=='P' ? 7 : 5);
        rows.push_back(r);
    }
    assert(r == "3215476");
    return rows;
}

vector<string> names(char x, char y) {
    vector<string> result;
    string g = rounds;
    do {
        if (g[x-'1'] != x || g[y-'1'] != y)
            continue;
        int count = 0;
        for (int i = 0; i < 7; i++)
            for (int j = i+1; j < 7; j++)
                count += g[i] > g[j];
        if (count % 2 == 0)
            result.push_back(g);
    } while (next_permutation(g.begin(),g.end()));
    assert(result.size() == G && result.front() == rounds);
    return result;
}

// From a set of possible names form its union with its image under p.
// Use eight table lookups on single bytes. Check every single-bit image.
struct Step {
    Mask lookup[8][256]{};
    explicit Step(const Perm &p) {
        for (int k = 0; k < 8; k++)
            for (unsigned v = 1; v < 256; v++) {
                int b = k*8 + countr_zero(v);
                lookup[k][v] = lookup[k][v & (v-1)] | (b < G ? bit(p[b]) : 0);
            }
        for (int i = 0; i < G; i++)
            assert(options(bit(i)) == (bit(i) | bit(p[i])));
    }
    Mask options(Mask d) const {
        Mask v = d;
        for (int k = 0; k < 8; k++) {
            v |= lookup[k][d & 255];
            d >>= 8;
        }
        return v;
    }
};

struct Conflict { int other; Mask forbidden; };
struct Piece {
    const Step *left, *right;
    int prev, next;
    Perm change;
    int priority[G+1];
    vector<Conflict> exclude[G];
};
Piece parts[maxPieces];
int n;
map<Perm,Step> tables;
Mask occurrences[suffixSpace][maxPieces];
vector<int> cuts;
string original, label, pairName;
long long nodes, solutions;

void prepare(int x, int y, const vector<string> &rows) {
    auto nameset = names('1'+x,'1'+y);
    cuts.clear();
    for (int i = 0; i < length; i++) {
        const auto &r = rows[i];
        if (r.find('1'+x) < 4 && r.find('1'+y) < 4)
            cuts.push_back(i);
    }
    n = cuts.size();
    assert(2 <= n && n <= maxPieces);
    tables.clear();
    for (auto &v : occurrences)
        fill_n(v,n,0);
    vector<vector<int>> suffix(n*G);
    for (int i = 0; i < n; i++) {
        int j = (i+1)%n;
        int lo = cuts[i], hi = cuts[j];
        int size = (length+hi-lo)%length;
        auto &part = parts[i];
        for (int k = 2; k <= G; k++)
            part.priority[k] = int(10000*size/(log2(double(k))+0.2));
        // Compute the alternative at the call that begins the NEXT piece.
        // Undo the old call and make the opposite one instead.
        string other = rows[hi];
        step(other,original[hi]=='P' ? 7 : 5);
        step(other,original[hi]=='P' ? 5 : 7);
        string beta = rounds;
        for (int a = 0; a < 7; a++)
            beta[rows[hi][a]-'1'] = other[a];
        Perm p{}, q{};
        for (int k = 0; k < G; k++) {
            string h = applyName(nameset[k],beta);
            p[k] = find(nameset.begin(),nameset.end(),h) - nameset.begin();
            assert(0 <= p[k] && p[k] < G && p[k] != k);
            q[p[k]] = k;
            for (int a = lo; a != hi; a = (a+1)%length) {
                int s = 0;
                for (int b = 3; b < 7; b++)
                    s = 7*s + (nameset[k][rows[a][b]-'1']-'1');
                assert(!(occurrences[s][i] & bit(k)));
                occurrences[s][i] |= bit(k);
                suffix[G*i+k].push_back(s);
            }
        }
        for (int k = 0; k < G; k++)
            assert(q[p[k]] == k);
        part.change = p;
        part.next = j;
        part.right = &tables.try_emplace(p,p).first->second;
        parts[j].prev = i;
        parts[j].left = &tables.try_emplace(q,q).first->second;
    }
    for (int i = 0; i < n; i++)
        for (int k = 0; k < G; k++) {
            auto &bad = parts[i].exclude[k];
            bad.clear();
            Mask masks[maxPieces]{};
            for (int s : suffix[G*i+k])
                for (int j = 0; j < n; j++)
                    masks[j] |= occurrences[s][j];
            for (int j = 0; j < n; j++)
                if (i != j && masks[j])
                    bad.push_back({j,masks[j]});
        }
}

struct State {
    Mask dom[maxPieces];

    // Every restriction is a necessary consequence of a neighbouring
    // piece or a collision with an already determined piece.
    bool set(int first, Mask value) {
        assert(dom[first] & value);
        bool waiting[maxPieces]{};
        int list[maxPieces], top = 0;
        auto limit = [&](int i, Mask allowed) {
            Mask before = dom[i], after = before & allowed;
            if (after == before)
                return true;
            if (!after)
                return false;
            dom[i] = after;
            if (!waiting[i]) {
                waiting[i] = true;
                list[top++] = i;
            }
            return true;
        };
        if (!limit(first,value))
            return false;
        while (top) {
            int i = list[--top];
            waiting[i] = false;
            const auto &v = parts[i];
            Mask d = dom[i];
            if (!limit(v.prev,v.left->options(d)) || !limit(v.next,v.right->options(d)))
                return false;
            if (has_single_bit(d))
                for (const auto &e : v.exclude[countr_zero(d)])
                    if (!limit(e.other,~e.forbidden))
                        return false;
        }
        return true;
    }

    void search() const {
        nodes++;
        int best = -1, score = -1;
        for (int i = 0; i < n; i++) {
            int t = popcount(dom[i]);
            if (t > 1 && parts[i].priority[t] > score) {
                score = parts[i].priority[t];
                best = i;
            }
        }
        if (best < 0) {
            string word = original;
            for (int i = 0; i < n; i++) {
                int j = parts[i].next;
                if (dom[i] != dom[j]) {
                    assert(bit(parts[i].change[countr_zero(dom[i])]) == dom[j]);
                    char &c = word[cuts[j]];
                    c = c == 'B' ? 'P' : 'B';
                }
            }
            solutions++;
            if (word != original)
                cout << "alternative " << label << " " << pairName << " " << word << endl;
            return;
        }
        for (Mask vals = dom[best]; vals; vals &= vals-1) {
            State child = *this;
            if (child.set(best,vals & -vals))
                child.search();
        }
    }
};
} // namespace

int main() {
    string requested;
    while (cin >> label >> requested >> original) {
        auto rows = points(original);
        for (int x = 0; x < 7; x++)
            for (int y = x+1; y < 7; y++) {
                pairName = string(1,char('1'+x)) + char('1'+y);
                if (requested != "all" && requested != pairName)
                    continue;
                auto t = clock();
                prepare(x,y,rows);
                State root{};
                fill_n(root.dom,n,full);
                nodes = solutions = 0;
                // The last piece includes 3215476, required at the finish.
                if (root.set(n-1,1))
                    root.search();
                cout << "result " << label << ' ' << pairName << ' ' << n << ' '
                     << nodes << ' ' << solutions << ' ' << double(clock()-t)/CLOCKS_PER_SEC << endl;
            }
    }
    assert(cin.eof());
}
