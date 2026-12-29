// Exhaust the choices of six starts given a subset of the twenty passages.
// See twenty-open.md and twenty_rule.py. No catalogue is used. C++20.
// The first optional argument is the number of probes per branching choice.
// A second, nonzero node cap is for timing only. If reached, the output
// has status 1, which the Python verifier always rejects.
#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <stdexcept>
using namespace std;
namespace {
constexpr int N = 2520, J = 840, C = 1680;
#ifdef ERIN_SIXTH
constexpr int references = 7;
#elif defined(ERIN_GIVEN)
constexpr int references = 1;
#else
constexpr int references = 2;
#endif
// A value is a Boolean selection of an even six start. It occurs at one
// source joint, one destination joint and one class of three starts.
struct Cell {
    int ids[6];
    unsigned short ref[references];
};
struct Link {
    int id;
    int bit;
};
Cell cell[C];
Link use[N][3];
#if !defined(ERIN_SIXTH) && !defined(ERIN_GIVEN)
int give[20][16];
#endif
// The low six bits record selected starts, the next six exclusions.
// X removes all exceptional choices, S distinguishes a class from a joint.
constexpr int X = 4096, S = 8192;
struct Info {
    unsigned short force;
    unsigned char counts;
    bool exceptional;
};
Info table[12288];
int val[N], bits[C], trail[N];
int size_, exceptional = -1;
int lim = 1000, cap = 0;
long long nodes, calls, props;
int depth = 0;
void load() {
    int d[N]{};
    for (int j = 0; j < C; j++) {
        for (int i = 0; i < (j < J ? 6 : 3); i++) {
            int x;
            cin >> x;
            assert(cin && unsigned(x) < N && d[x] < 3);
            cell[j].ids[i] = x;
            use[x][d[x]++] = {j, 1 << i};
        }
        if (j < J) {
            for (auto &r : cell[j].ref) {
                int n;
                cin >> n;
                assert(cin && n >= 0 && n <= 3);
                r = 1 << n;
            }
        } else
            bits[j] = S;
    }
    for (int x : d)
        assert(x == 3);
#if !defined(ERIN_SIXTH) && !defined(ERIN_GIVEN)
    for (auto &v : give)
        for (int &x : v) {
            cin >> x;
            assert(cin && unsigned(x) < N);
        }
#endif
    // Intersect all permitted local completions. The forced bits are common
    // to all of them. If the count mask is empty this choice is impossible.
    for (int m = 0; m < 12288; m++) {
        int width = m >= S ? 7 : 63;
        unsigned short force = width * 65;
        bool special = true;
        int counts = 0;
        int on = m & 63, off = (m >> 6) & 63;
        for (int b = 0; b <= width; b++) {
            if ((b & on) != on || (b & off))
                continue;
            bool forbid = false;
            int h = popcount((unsigned)b & 7);
            if (m >= S) {
                if (h != 1)
                    continue;
            } else {
                if (h != popcount((unsigned)b >> 3))
                    continue;
                forbid = h == 1 && (b & 7) == b >> 3;
                if (forbid && (m & X))
                    continue;
            }
            counts |= 1 << h;
            special &= forbid;
            force &= b | ((b ^ width) << 6);
        }
        table[m] = {(unsigned short)(force & ~m), (unsigned char)counts, special};
    }
}
// Stop only when every joint forces the same reference table.
// watch[k] remembers a joint to check first. It affects speed only.
int watch[references];
bool known() {
    for (int k = 0; k < references; k++) {
        int q = watch[k];
        if (table[bits[q]].counts != cell[q].ref[k])
            continue;
        do {
            if (++q == J)
                q = 0;
            if (q == watch[k])
                return true;
        } while (table[bits[q]].counts == cell[q].ref[k]);
        watch[k] = q;
    }
    return false;
}
bool setone(int x, int b) {
    if (val[x] != -1)
        return val[x] == b;
    val[x] = b;
    trail[size_++] = x;
    return true;
}
// Slots [0,done) of the trail have been copied into the local bitsets.
// The rest of the trail is the queue of new decisions.
int done = 0;
bool update(int i) {
    Info a = table[bits[i]];
    if (!a.counts)
        return false;
    unsigned v = a.force;
    while (v) {
        int j = countr_zero(v);
        int b = j < 6;
        if (!setone(cell[i].ids[b ? j : j - 6], b))
            return false;
        v &= v - 1;
    }
    // If every remaining choice here needs the missing arrow, no
    // other joint may use it. Write X even on failure so undo is uniform.
    if (a.exceptional && i != exceptional) {
        if (exceptional != -1)
            return false;
        exceptional = i;
        for (int j = 0; j < J; j++)
            if (j != i) {
                bits[j] |= X;
                if (!update(j)) {
                    for (++j; j < J; j++)
                        if (j != i)
                            bits[j] |= X;
                    return false;
                }
            }
    }
    return true;
}
bool fix(int x, int b) {
    if (!setone(x, b))
        return false;
    while (done < size_) {
        int y = trail[done++], shift = val[y] ? 0 : 6;
        ++props;
        for (auto [j, t] : use[y])
            bits[j] |= t << shift;
        for (auto [j, t] : use[y])
            if (!update(j))
                return false;
    }
    return true;
}
void undo(int prev, int ex) {
    while (done > prev) {
        int x = trail[--done], shift = val[x] ? 0 : 6;
        for (auto [j, t] : use[x])
            bits[j] ^= t << shift;
    }
    while (size_ > prev)
        val[trail[--size_]] = -1;
    if (ex != exceptional) {
        exceptional = ex;
        for (int j = 0; j < J; j++)
            bits[j] &= ~X;
    }
}
int choose() {
    int best = -1, score = 0, tested = 0;
    // Try both values. If just one survives, keep it fixed. Among the
    // other candidates prefer one forcing many decisions on both sides.
    for (int x = 0; x < N; x++)
        if (val[x] < 0) {
            int mark = size_, old = exceptional;
            ++calls;
            bool l = fix(x, 0) && !known();
            int n = size_ - mark;

            undo(mark, old);
            bool r = fix(x, 1) && !known();
            if (!l) {
                if (!r)
                    return -1;
                continue;
            }
            int m = size_ - mark;
            undo(mark, old);
            if (!r) {
                if (!fix(x, 0) || known())
                    return -1;
                continue;
            }
            int v = (n + 1) * (m + 1);
            if (v > score) {
                best = x;
                score = v;
            }
            if (++tested >= lim)
                break;
        }
    if (size_ == N)
        return -2;
    assert(best >= 0);
    return best;
}
bool outside(int d) {
    if (known())
        return false;
    if (++nodes > cap && cap)
        throw runtime_error("limit");
    depth = max(depth, d);
    while (true) {
        int x = choose();
        if (x == -1 || known())
            return false;
        if (x == -2) {
            cout << "witness";
            for (int i = 0; i < N; i++)
                if (val[i])
                    cout << " " << i;
            cout << endl;
            return true;
        }
        // A later probe may already have decided the best candidate.
        if (val[x] >= 0)
            continue;
        int mark = size_, old = exceptional;
        if (fix(x, 1) && outside(d + 1))
            return true;
        undo(mark, old);
        return fix(x, 0) && outside(d + 1);
    }
}
} // namespace
#if !defined(ERIN_SIXTH) && !defined(ERIN_GIVEN)
int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    load();
    if (argc > 1)
        lim = stoi(argv[1]);
    if (argc > 2)
        cap = stoi(argv[2]);
    assert(argc <= 3 && lim > 0 && cap >= 0);
    fill(val, val + N, -1);
    unsigned s;
    while (cin >> s) {
        assert(s < (1u << 20));
        double tm = clock();
        nodes = calls = props = depth = 0;
        int st = 0;
        bool ok = true;
        for (int i = 0; i < 20; i++)
            if (s >> i & 1)
                for (int x : give[i])
                    ok = ok && fix(x, 1);
        try {
            if (ok && outside(0))
                st = 2;
        } catch (const runtime_error &) {
            st = 1;
        }
        cout << "end " << s << " " << st << " " << nodes << " " << depth << " " << calls << " "
             << (clock() - tm) / CLOCKS_PER_SEC << " " << props << endl;
        undo(0, -1);
        fill(watch, watch + references, 0);
        assert(size_ == 0 && exceptional == -1);
        for (int j = 0; j < C; j++)
            assert(bits[j] == (j < J ? 0 : S));
    }
    assert(cin.eof());
}
#endif
