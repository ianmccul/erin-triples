// Verify that at most t missing common products imply none are missing.
// Input is generated from Erin place notation by product_inclusions.py.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <random>
#include <vector>

#ifdef NDEBUG
#error This checker requires assertions
#endif

namespace {
constexpr int starts = 2520, joints = 840, constraints = 1680;
struct Position {
    int row, bit;
};
struct Row {
    int at[6];
};
Row rows[constraints];
Position occurs[starts][3];
short forces[2][4096];

void geometry() {
    std::array<int, 17> words;
    for (int& w : words) {
        std::cin >> w;
        assert(0 <= w && w < 64);
    }
    int seen[starts]{};
    for (int j = 0; j < constraints; ++j) {
        for (int p = 0; p < (j < joints ? 6 : 3); ++p) {
            int& i = rows[j].at[p];
            std::cin >> i;
            assert(0 <= i && i < starts && seen[i] < 3);
            occurs[i][seen[i]++] = {j, p};
        }
    }
    for (int n : seen) assert(n == 3);
    assert(std::cin);

    // A partial assignment has six forbidden bits and six required bits.
    // A negative result is a contradiction. Otherwise the result lists
    // the additional bits common to every remaining word.
    for (int suffix : {0, 1}) {
        for (int k = 0; k < 4096; ++k) {
            int zero = k & 63, one = k >> 6;
            int yes = suffix ? 7 : 63, no = yes;
            bool possible = false;
            for (int i = 0; i < (suffix ? 3 : 17); ++i) {
                int w = suffix ? 1 << i : words[i];
                if ((w & zero) || (~w & one)) continue;
                possible = true;
                yes &= w;
                no &= ~w;
            }
            forces[suffix][k] = possible ? (no & ~zero) | ((yes & ~one) << 6) : -1;
        }
    }
}

struct State {
    short local[constraints]{};
    // 0 means unknown, 1 means excluded, 2 means selected.
    unsigned char value[starts]{};
};

struct Queue {
    int list[starts], used = 0, next = 0;

    bool fix(State& s, int i, int b) {
        if (s.value[i]) return s.value[i] == 1+b;
        s.value[i] = 1+b;
        list[used++] = i;
        return true;
    }

    bool propagate(State& s) {
        while (next < used) {
            int i = list[next++], b = s.value[i]-1;
            for (auto [j, p] : occurs[i]) {
                s.local[j] |= 1 << (p+6*b);
                int f = forces[j >= joints][s.local[j]];
                if (f < 0) return false;
                while (f) {
                    int u = std::countr_zero(unsigned(f));
                    f &= f-1;
                    if (!fix(s, rows[j].at[u%6], u/6)) return false;
                }
            }
        }
        return true;
    }
};

bool assume(State& s, int i, int b, int& impact) {
    Queue q;
    bool ok = q.fix(s, i, b) && q.propagate(s);
    impact = q.used;
    return ok;
}

std::uint64_t nodes, subcases;
int deepest;

// True only on a proof by contradiction. A depth cutoff is inconclusive.
// Probe both values of every bit, forcing the other if one fails.
// The impact scores decide the order of branching only.
bool impossible(State& s, int depth) {
    ++nodes;
    int pass = 0;
    for (;;) {
        int score = 0, pick = -1, changes = 0, count[2], unused;
        for (int i = 0; i < starts; ++i) {
            if (s.value[i]) continue;
            for (int b : {0, 1}) {
                State child = s;
                if (!assume(child, i, b, count[b])) {
                    if (!assume(s, i, 1-b, unused)) return true;
                    ++changes;
                    break;
                }
            }
            if (!s.value[i]) {
                int weight = (count[0]+1)*(count[1]+1);
                if (weight > score) {
                    score = weight;
                    pick = i;
                }
            }
        }
        if (changes && pass++ == 0) continue;
        if (pick < 0 || depth == 0) return false;
        if (s.value[pick]) continue;
        for (int b : {0, 1}) {
            State child = s;
            if (assume(child, pick, b, unused) && !impossible(child, depth-1))
                return false;
        }
        return true;
    }
}

// Try to force each still unknown factor to one. There is a known
// completion with all these factors selected, so zero is never forced.
bool recover(State& s, const std::vector<int>& need, int depth) {
    for (;;) {
        int pick = -1, best = 0, changes = 0, impact;
        for (int i : need) {
            if (s.value[i] == 2) continue;
            assert(!s.value[i]);
            State child = s;
            if (!assume(child, i, 0, impact)) {
                assert(assume(s, i, 1, impact));
                ++changes;
            } else if (impact > best) {
                best = impact;
                pick = i;
            }
        }
        if (pick < 0) return true;
        if (changes) continue;
        State child = s;
        assert(assume(child, pick, 0, impact));
        if (!impossible(child, depth)) return false;
        assert(assume(s, pick, 1, impact));
    }
}

struct Product {
    int a, b;
};
std::vector<Product> common;
int limit;
std::mt19937 partition;

// Assume every missing product belongs to the indicated set. If the
// deductions stall, partition the unresolved products into limit+1
// groups. At least one group is intact. Try every group in that role.
bool prove(const std::vector<int>& allowed, int level) {
    ++subcases;
    deepest = std::max(deepest, level);
    State s;
    Queue q;
    std::vector<int> need;
    int n = int(common.size());
    for (int i = 0; i < n; ++i) {
        auto [a, b] = common[i];
        if (allowed[i]) {
            need.push_back(a);
            need.push_back(b);
        } else {
            assert(q.fix(s, a, 1) && q.fix(s, b, 1));
        }
    }
    assert(q.propagate(s));
    if (recover(s, need, 11)) return true;

    std::vector<int> unresolved;
    for (int i = 0; i < n; ++i) {
        auto [a, b] = common[i];
        if (!s.value[a] || !s.value[b]) {
            assert(allowed[i]);
            unresolved.push_back(i);
        }
    }
    assert(!unresolved.empty());
    if (int(unresolved.size()) <= limit) return recover(s, need, 32);
    std::shuffle(unresolved.begin(), unresolved.end(), partition);
    for (int j = 0; j <= limit; ++j) {
        std::vector<int> next(n);
        for (int k = 0; k < int(unresolved.size()); ++k)
            if (k%(limit+1) != j) next[unresolved[k]] = 1;
        if (!prove(next, level+1)) return false;
    }
    return true;
}

void check(int kind, int n) {
    std::cin >> limit;
    assert(1 <= limit && limit <= 16 && limit < n && n <= starts);
    common.resize(n);
    for (auto& [a, b] : common) {
        std::cin >> a >> b;
        assert(0 <= a && a < starts && 0 <= b && b < starts && a != b);
    }
    assert(std::cin);
    int dim = limit + (kind == 15);
    int size = 1 << dim;
    nodes = subcases = deepest = 0;
    // Arbitrary labels, which need not be distinct. Every affine flat
    // of the specified codimension is tested, independently of this seed.
    std::mt19937 generator((kind == 3 || kind == 15 ? 164 : 155) + kind);
    partition.seed(56);
    std::vector<int> code(n), allowed(n);
    for (int& a : code) a = generator()%size;
    int tested = 0;
    for (int g = 1; g < size; ++g) {
        for (int h = dim == limit ? 0 : g+1; h < size; ++h) {
            // Take the two smallest vectors in each 2-dimensional
            // space of linear forms. h=0 denotes a single equation.
            if (h && (g^h) < h) continue;
            for (int side = 0; side < (h ? 4 : 2); ++side) {
                for (int j = 0; j < n; ++j) {
                    int u = std::popcount(unsigned(code[j] & g))%2;
                    int v = std::popcount(unsigned(code[j] & h))%2;
                    allowed[j] = (u + 2*v == side);
                }
                if (!prove(allowed, 0)) {
                    std::cerr << "Unproved case " << kind << ' ' << g
                              << ' ' << h << ' ' << side << std::endl;
                    std::abort();
                }
                ++tested;
            }
            if (!h) break;
        }
    }
    assert(tested == (dim == limit ? 2*(size-1) : 4*(size-1)*(size-2)/6));
    std::cout << kind << ' ' << limit << ' ' << tested << ' ' << subcases
              << ' ' << deepest << ' ' << nodes << std::endl;
}
}  // namespace

int main() {
    geometry();
    for (;;) {
        int k, n;
        std::cin >> k;
        assert(std::cin);
        if (!k) break;
        std::cin >> n;
        check(k, n);
    }
}
