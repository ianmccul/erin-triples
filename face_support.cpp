// Enumerate supports of small nonzero face sums up to bell relabelling.
// The Python driver supplies the permutations and a binary parity check.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>

#ifdef NDEBUG
#error This checker requires assertions
#endif

namespace {
using Word = std::uint64_t;
using Wide = unsigned __int128;
constexpr int cubes = 70, group = 5040, max_size = 13, split_depth = 6;
struct Column {
    Word x[4];
    void add(const Column& b) {
        for (int i = 0; i < 4; ++i) x[i] ^= b.x[i];
    }
    int first() const {
        for (int i = 0; i < 4; ++i)
            if (x[i]) return i*64 + std::countr_zero(x[i]);
        return -1;
    }
};
struct Map { unsigned char x[cubes]; };
std::vector<Map> both[cubes][cubes];
int least[cubes][cubes];
Column check[cubes][6];
int selected[max_size];
Word orbits[max_size+1], labelled[max_size+1], words[max_size+1];
Column basis[256];
bool used[256];
Wide witness[256], dependencies[6*max_size];
int limit, part, parts;

void read_input() {
    std::vector<Map> to[cubes];
    for (int t = 0; t < group; ++t) {
        Map g;
        int z = -1;
        Wide all = 0;
        for (int i = 0; i < cubes; ++i) {
            int x;
            std::cin >> x;
            assert(std::cin && x >= 0 && x < cubes);
            g.x[i] = x;
            if (x == 0) z = i;
            all |= Wide(1) << x;
        }
        assert(all == (Wide(1) << cubes)-1 && z >= 0);
        to[z].push_back(g);
    }
    for (int j = 0; j < cubes; ++j) {
        assert(to[j].size() == group/cubes);
        for (int i = 0; i < cubes; ++i) if (i != j) {
            int m = cubes;
            for (auto& g : to[j]) m = std::min(m, int(g.x[i]));
            least[j][i] = m;
            for (auto& g : to[j]) if (g.x[i] == m) both[j][i].push_back(g);
        }
    }
    for (auto& row : check) for (auto& col : row) for (auto& x : col.x) std::cin >> x;
    assert(std::cin);
}

// Return zero unless the sorted support is lexicographically least.
// Its shorter prefix was already tested. A smaller pair now contains
// the added element. Otherwise equality on the first two points is
// necessary, and each permutation that can tie is inspected once.
int stabilizer(int k, Wide mask) {
    if (k == 1) return group/cubes;
    int a = selected[1], last = selected[k-1];
    for (int i = 0; i < k-1; ++i)
        if (least[selected[i]][last] < a || least[last][selected[i]] < a) return 0;
    int n = 0;
    for (int u = 0; u < k; ++u) for (int v = 0; v < k; ++v) {
        if (u == v || least[selected[u]][selected[v]] != a) continue;
        for (const auto& g : both[selected[u]][selected[v]]) {
            Wide image = 0;
            for (int i = 0; i < k; ++i) image |= Wide(1) << g.x[selected[i]];
            Wide d = mask ^ image;
            if ((d & -d) & image) return 0;
            n += !d;
        }
    }
    return n;
}

void report(int k, int h, int nullity) {
    // Every nonzero combination, testing exact support in six-bit groups.
    assert(nullity < 20);
    Wide value = 0;
    for (int i = 1; i < (1 << nullity); ++i) {
        value ^= dependencies[std::countr_zero(unsigned(i))];
        bool full = true;
        for (int j = 0; j < k; ++j) if (!((value >> (6*j)) & 63)) full = false;
        if (!full) continue;
        std::cout << "support " << k << ' ' << h;
        for (int j = 0; j < k; ++j) std::cout << ' ' << selected[j];
        std::cout << ' ' << Word(value >> 64) << ' ' << Word(value) << '\n';
        ++words[k];
    }
}

void visit(int m, int start, Wide mask, int nullity) {
    for (int j = start; j < cubes; ++j) {
        selected[m] = j;
        Wide s = mask | (Wide(1) << j);
        int k = m+1;
        int h = stabilizer(k, s);
        if (!h) continue;
        assert(h > 0 && group % h == 0);
        ++orbits[k];
        labelled[k] += group/h;

        // Augment the column basis, tracking the exact dependencies.
        int pivots[6], np = 0, n = nullity;
        for (int a = 0; a < 6; ++a) {
            Column col = check[j][a];
            Wide v = Wide(1) << (6*m+a);
            for (;;) {
                int l = col.first();
                if (l < 0) {
                    dependencies[n++] = v;
                    break;
                }
                if (!used[l]) {
                    basis[l] = col;
                    witness[l] = v;
                    pivots[np++] = l;
                    used[l] = true;
                    break;
                }
                col.add(basis[l]);
                v ^= witness[l];
            }
        }
        if (n) report(k, h, n);
        if (k < limit && (k != split_depth || (orbits[k]-1) % parts == Word(part)))
            visit(k, j+1, s, n);
        for (int a = 0; a < np; ++a) used[pivots[a]] = false;
        if (m == 0) break;  // transitive action
    }
}
} // namespace

int main(int argc, char** argv) {
    assert(argc == 4);
    limit = std::atoi(argv[1]);
    part = std::atoi(argv[2]);
    parts = std::atoi(argv[3]);
    assert(limit >= 1 && limit <= max_size && part >= 0 && part < parts);
    read_input();
    visit(0, 0, 0, 0);
    Word total = 1;
    for (int i = 1; i <= limit; ++i) {
        total = total*(cubes+1-i)/i;
        std::cout << "orbits " << i << ' ' << orbits[i] << ' ' << labelled[i]
                  << ' ' << words[i] << '\n';
        if (parts == 1 || i <= split_depth) assert(total == labelled[i]);
    }
}
