// Recover all counts using only positive singleton-plain tests.
// The Python front end provides the geometry and checks every result.
#include "singleton_joints.hpp"
#include <algorithm>
#include <array>

#ifdef NDEBUG
#error This checker requires assertions
#endif

namespace {
using std::cout;
constexpr int all_states = (1 << 17)-1;
constexpr int count_rows = 1680;
int reference[840], unanimous[all_states+1], possible[all_states+1], suffix[8];
int full, plain, mask[2][12];

struct Entry { int list, compatible; };
Entry other_lists[count_rows][12][2];

void setup() {
    read_joints();
    full = all_states;
    for (int w : choices[3])
        plain |= 1 << (std::find(choices[0].begin(), choices[0].end(), w)-choices[0].begin());
    assert(std::popcount(unsigned(plain)) == 3);

    // The low six bits force starts in, the high six force starts out.
    // In this search a joint retains its full set of possible states.
    unanimous[0] = every_bit;
    for (unsigned v = 1; v <= all_states; ++v) {
        int w = choices[0][std::countr_zero(v)];
        unanimous[v] = unanimous[v & (v-1)] & (w + 64*(63 ^ w));
        possible[v] = possible[v & (v-1)] | (1 << std::popcount(unsigned(w & 7)));
        if (v <= 7) suffix[v] = 64*(7 ^ v) + (std::has_single_bit(v) ? v : 0);
    }
    for (int i = 0; i < 12; ++i) {
        for (int j = 0; j < 17; ++j)
            if (unanimous[1 << j] >> i & 1) mask[0][i] |= 1 << j;
        for (int j = 0; j < 3; ++j)
            if (suffix[1 << j] >> i & 1) mask[1][i] |= 1 << j;
    }
    for (int p = 0; p < count_rows; ++p) {
        for (int i = 0; i < (p < 840 ? 6 : 3); ++i) {
            int r = p < 840 ? joint[p][i] : (p-840)*3+i;
            for (int b : {0, 6}) {
                auto& next = other_lists[p][i+b];
                int n = 0;
                if (p < 840) next[n++] = {840+r/3, mask[1][r%3+b]};
                for (auto [q, z] : other[r])
                    if (q != p) next[n++] = {q, mask[0][z+b]};
                assert(n == 2);
            }
        }
    }
}

struct Domains {
    int d[count_rows];

    bool settled() const {
        for (int j = 0; j < 840; ++j)
            if (possible[d[j]] != (1 << reference[j])) return false;
        return true;
    }

    bool restrict_list(int p, int allowed, int& impact) {
        // Each occurrence can become forced at most once. All sets at
        // the root are nonempty and have no unanimous start bits.
        int pending[3*2520], size = 0;
        auto narrow = [&](int q, int filter) {
            int old = d[q], next = old & filter;
            if (next == old) return true;
            if (!next) return false;
            ++impact;
            d[q] = next;
            int extra = q < 840 ? unanimous[next] ^ unanimous[old] : suffix[next] ^ suffix[old];
            if (extra) pending[size++] = q*4096+extra;
            return true;
        };
        if (!narrow(p, allowed)) return false;
        while (size) {
            int word = pending[--size];
            for (unsigned m = word & every_bit; m; m &= m-1)
                for (auto [q, filter] : other_lists[word >> 12][std::countr_zero(m)])
                    if (!narrow(q, filter)) return false;
        }
        return true;
    }
};

long long nodes, probes, settled;
int deepest;

// Return false only for a proved contradiction. On any other return
// every surviving completion must have the same reference counts.
bool prove(Domains& u, int depth) {
    ++nodes;
    deepest = std::max(deepest, depth);
    int branch = -1;
    for (;;) {
        if (u.settled()) {
            ++settled;
            return true;
        }
        int best = -1;
        bool changed = false;
        for (int j = 0; j < 840; ++j) {
            if (std::has_single_bit(unsigned(u.d[j]))) continue;
            int least = 100000, total = 0, n = 0;
            for (unsigned options = u.d[j]; options; options &= options-1) {
                int bit = options & -options, impact = 0;
                Domains trial = u;
                ++probes;
                if (!trial.restrict_list(j, bit, impact)) {
                    int unused = 0;
                    if (!u.restrict_list(j, ~bit, unused)) return false;
                    changed = true;
                } else {
                    total += impact;
                    least = std::min(least, impact);
                    ++n;
                }
            }
            // Only the branching order depends on this score.
            if (n > 1) {
                int score = least*1000/(n-1) + total*250/n/n;
                if (score > best) {
                    best = score;
                    branch = j;
                }
            }
        }
        if (!changed) break;
    }

    // All options must be accounted for. An unapproved count vector
    // with no further split would invalidate the claimed implication.
    assert(branch >= 0 && !std::has_single_bit(unsigned(u.d[branch])));
    bool any = false;
    for (unsigned a = u.d[branch]; a; a &= a-1) {
        Domains v = u;
        int impact = 0;
        if (v.restrict_list(branch, a & -a, impact) && prove(v, depth+1)) any = true;
    }
    return any;
}
} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    cin.tie(nullptr);
    setup();
    for (;;) {
        int label;
        cin >> label;
        assert(cin);
        if (!label) return 0;
        Domains initial;
        int total = 0;
        for (int j = 0; j < 840; ++j) {
            int required;
            cin >> reference[j] >> required;
            assert(cin && reference[j] >= 0 && reference[j] <= 3);
            assert(required == 0 || (required == 1 && reference[j] == 1));
            total += required;
            initial.d[j] = required ? plain : full;
            initial.d[j+840] = 7;
        }
        nodes = probes = settled = deepest = 0;
        assert(prove(initial, 0) && settled);
        cout << "checked " << label << ' ' << total << ' ' << nodes << ' ' << probes
             << ' ' << settled << ' ' << deepest << std::endl;
    }
}
