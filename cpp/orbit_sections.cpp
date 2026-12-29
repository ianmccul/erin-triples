// Parities invariant under a group of order six with orbits of
// sizes 2, 2 and 3. The input basis puts the visible coordinates
// above the kernel. The first pass keeps all choices on triples
// containing at least two of 567, plus every incident corner.
// See orbit-sections.md. Compile with assertions enabled.
#define ERIN_TRIPLE
#include "paired_actions.cpp"
#include <fstream>
namespace {
Mask part;
int hidden;
vector<int> core, outer;
void prep(const char *name) {
    ifstream in(name);
    in >> hidden;
    vector<Word> inverse(dim);
    original.resize(dim);
    for (int i = 0; i < 26; i++) {
        int c;
        in >> c;
        assert(in && 0 <= c && c < 70);
        part |= Mask(1) << c;
        core.push_back(c);
    }
    for (auto &x : original)
        in >> x;
    for (auto &x : inverse)
        in >> x;
    assert(in && size(part) == 26);
    vector<Field> changed = raw;
    for (int i = 0; i < dim; ++i) {
        assert(to_original(inverse, original[i]) == (Word(1) << i));
        changed[i + 1] = value(raw, original[i]);
        for (int c = 0; c < 70; ++c) {
            changed[i + 1][c] ^= raw[0][c];
            if (i < hidden && (part >> c & 1))
                assert(!changed[i + 1][c]);
        }
    }
    raw.swap(changed);
    for (auto &m : images) {
        auto old = m.change;
        for (int j = 0; j < dim; ++j) {
            m.change[j] = to_original(inverse, to_original(old, original[j]));
            if (j < hidden)
                assert(m.change[j] < (Word(1) << hidden));
        }
    }
    for (int c = 0; c < 70; c++)
        if (!(part >> c & 1)) {
            unsigned p = 0;
            for (int i = 0; i < 24; ++i)
                if (neighbor[c][i] & part)
                    p |= 1 << i;
            if (p) {
                assert(popcount(p) == 8);
                outer.push_back(c);
            }
        }
    assert(outer.size() == 36);
    assert(images.size() == 8 && ((label == 79 && dim == 37 && hidden == 10) ||
                                  (label == 80 && dim == 44 && hidden == 12)));
}
constexpr int M = 98;
// On a triple with a single member of 567 we know two outgoing
// corners and two incoming corners. A corner and its opposite on
// the other side have one common edge. The two groups of five
// edges are disjoint, so their colourings are independent.
struct Partial {
    int u, v;
    Domain bits[16];
    int key(unsigned p) const {
        return int((p >> (u * 3) & 3) | ((p >> (12 + v * 3) & 3) << 2));
    }
    const Domain *get(int id) const {
        return &bits[key(table[id].parity)];
    }
    void fill(int x, int y) {
        u = x;
        v = y;
        for (int k = 0; k < 243; k++) {
            int pat[24]{};
            int z = k;
            for (int a = 0; a < 4; a++)
                for (int b = 0; b < 4; b++)
                    if (a != b && (a == x || b == y)) {
                        int c = z % 3;
                        z /= 3;
                        if (a == x)
                            pat[3 * a + c] |= 1 << (b - (b > a));
                        if (b == y)
                            pat[12 + 3 * b + c] |= 1 << (a - (a > b));
                    }
            unsigned p = 0;
            for (int i = 0; i < 24; i++)
                p |= unsigned(popcount(unsigned(pat[i])) & 1) << i;
            add_choice(bits[key(p)], k, pat, p);
        }
        for (auto &b : bits)
            assert(b.all);
    }
};
int src[M], dest[M][24], owner[70][24];
unsigned valid[M];
const Domain *loc[M];
Partial frag[4][4];
Partial *smaller[M];
Mask every = (Mask(1) << M) - 1;
struct Local {
    Mask remaining[M];
    Mask sent[M]{};
    Mask &operator[](int i) {
        return remaining[i];
    }
};
void build() {
    int n = 0;
    for (int x = 0; x < 4; x++)
        for (int y = 0; y < 4; y++)
            if (x != y)
                frag[x][y].fill(x, y);
    for (int c : core) {
        src[n] = c;
        valid[n++] = (1 << 24) - 1;
    }
    for (int c : outer) {
        int p = 0;
        for (int i = 0; i < 12; ++i)
            if (neighbor[c][i] & part)
                p |= 1 << (i / 3);
        assert(popcount(unsigned(p)) == 2);
        for (int x = 0; x < 4; x++)
            if (p >> x & 1) {
                int y = countr_zero(unsigned(p ^ (1 << x)));
                smaller[n] = &frag[x][y];
                src[n] = c;
                valid[n] = (7 << (3 * x)) | (7 << (12 + 3 * y));
                unsigned parity = table[raw[0][c]].parity;
                for (int j = 1; j <= hidden; ++j)
                    assert(!((parity ^ table[raw[0][c] ^ raw[j][c]].parity) & valid[n]));
                ++n;
            }
    }
    assert(n == M);
    for (auto &a : owner)
        fill_n(a, 24, -1);
    for (int j = 0; j < M; j++)
        for (int i = 0; i < 24; i++)
            if (valid[j] >> i & 1) {
                assert(owner[src[j]][i] == -1);
                owner[src[j]][i] = j;
            }
    for (int j = 0; j < M; j++)
        for (int i = 0; i < 24; i++)
            if (valid[j] >> i & 1) {
                auto &e = links[src[j]][i];
                dest[j][i] = owner[e.cube][e.slot];
                assert(dest[j][i] >= 0);
            }
}
// Discard the chosen triple entirely and lift the singleton
// test at every link that could be exceptional for this triple.
// Timeouts pass the field on. Only contradictions prune.
int weight[M];
struct Relax {
    int drop;
    Mask used{}, send[M]{};
    unsigned pending[M]{};
    void init(int hole) {
        drop = hole;
        used = every;
        for (int j = 0; j < M; ++j)
            if (src[j] == hole)
                used ^= Mask(1) << j;
        for (int j = 0; j < M; j++)
            if (src[j] != hole) {
                int c = src[j];
                Mask p = 0;
                for (int i = 0; i < 24; i++)
                    if ((valid[j] >> i & 1) && links[c][i].cube != hole)
                        p |= (Mask(1) << i) | (Mask(1) << (i + 24)) |
                             (Mask(7) << (48 + 3 * i));
                for (auto &e : edges)
                    for (auto &a : e.edges)
                        if (a.missing == hole) {
                            for (int k = 0; k < 72; ++k)
                                if (partner[c][k] == 36 * a.cube + a.pos)
                                    p &= ~(Mask(1) << (48 + k));
                        }
                pending[j] = unsigned(p) & 4095;
                send[j] = p;
            }
    }
    bool possible(Local &st, Queue q) const {
        if (++proof_nodes > stop)
            return true;
        while (q.waiting) {
            int c = q.pop();
            Mask x = exclusions(*loc[c], st[c]) & send[c];
            Mask add = x & ~st.sent[c];
            st.sent[c] = x;
            for (; add; add &= add - 1) {
                int k = first(add);
                int i = k < 48 ? k % 24 : (k - 48) / 3;
                const auto &e = links[src[c]][i];
                int v = dest[c][i];
                const auto &u = loc[v]->slot[e.slot];
                Mask cut = k < 24   ? u.small
                           : k < 48 ? ~u.small
                                    : u.singleton[e.forbidden[(k - 48) % 3]];
                Mask &y = st[v];
                if (y & cut) {
                    y &= ~cut;
                    if (!y) {
                        ++weight[c];
                        ++weight[v];
                        return false;
                    }
                    q.add(v);
                }
            }
        }
        int p = -1, best = 0;
        Mask d = 0;
        for (int c = 0; c < M; ++c) {
            unsigned a = pending[c] & ~unsigned(st.sent[c] | (st.sent[c] >> 24));
            if (!a)
                continue;
            // The two orderings affect speed only. Always try both halves.
            int n = size(st[c]);
            assert(n > 1);
            int score = label == 79 ? 130 - n : weight[c] * 512 / n;
            if (score <= best)
                continue;
            p = c;
            best = score;
            d = st[c] & loc[c]->slot[countr_zero(a)].small;
        }
        if (p < 0)
            return true;
        assert(d && d != st[p]);
        Queue k{Mask(1) << p};
        Local t = st;
        t[p] = d;
        if (possible(t, k))
            return true;
        st[p] ^= d;
        return possible(st, k);
    }
    bool accepts(const Local &s) const {
        stop = proof_nodes + limit_per_test;
        Local a = s;
        return possible(a, Queue{used});
    }
};
vector<Relax> check;
void start() {
    build();
    Mask dealt = 0;
    for (const auto &e : edges)
        if (!(dealt & e.sites)) {
            assert(!(e.sites & part) || !(e.sites & ~part));
            check.emplace_back();
            check.back().init(first(e.sites));
            dealt |= e.sites;
        }
    assert(dealt == all_cubes);
    for (auto &e : edges) {
        auto &test = *find_if(check.begin(), check.end(),
                              [&](auto &t) { return e.sites >> t.drop & 1; });
        bool ok = false;
        for (auto &s : e.edges)
            if (s.missing == test.drop) {
                auto &t = links[s.cube][s.pos / 3];
                int k = 3 * t.slot + t.forbidden[s.pos % 3];
                int f = owner[s.cube][s.pos / 3], b = owner[t.cube][t.slot];
                assert((f < 0) == (b < 0));
                ok |= (f < 0) || (!(test.send[f] >> (48 + s.pos) & 1) &&
                                  !(test.send[b] >> (48 + k) & 1));
            }
        assert(ok);
    }
}
Word hits1, tests, scans;
bool test(Word x) {
    auto v = value(raw, x << hidden);
    Local s{};
    for (int j = 0; j < M; ++j) {
        int c = src[j];
        loc[j] = j < 26 ? &table[v[c]] : smaller[j]->get(v[c]);
        s[j] = loc[j]->all;
    }
    fill_n(weight, M, 1);
    for (auto &t : check) {
        ++tests;
        if (t.accepts(s))
            return true;
    }
    return false;
}
void probe(Word a, Word b) {
    auto start = chrono::steady_clock::now();
    assert(a < b && b <= Word(1) << (dim - hidden));
    Word represented = 0;
    for (Word i = a; i < b; ++i) {
        Word x = i;
        // Representative of the normalizer, after permuting the input scan.
        x = (x * 1325007291 + 25833767) & ((Word(1) << (dim - hidden)) - 1);
        int n = 0;
        Word orbit[8];
        for (auto &m : images) {
            Word y = to_original(m.change, x << hidden) >> hidden;
            if (y < x) {
                n = 0;
                break;
            }
            if (find(orbit, orbit + n, y) == orbit + n)
                orbit[n++] = y;
        }
        if (!n)
            continue;
        assert(8 % n == 0);
        represented += n;
        ++scans;
        if (test(x)) {
            ++hits1;
            cout << "ok " << x << '\n';
        }
    }
    cout << "end " << label << " " << a << " " << b << " " << scans << " " << represented
         << " " << hits1 << " " << tests << " " << proof_nodes << " "
         << chrono::duration<double>(chrono::steady_clock::now() - start).count() << endl;
}
} // namespace
#ifndef ERIN_ORBIT_LIFT
int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    assert(argc == 5);
    read_input();
    prep(argv[1]);
    limit_per_test = stoull(argv[4]);
    start();
    probe(stoull(argv[2]), stoull(argv[3]));
}

#endif
