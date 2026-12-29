// Allow all omissions, keeping just the parity agreements of two full
// covers. Input and validation by near_mixtures.py. See near-mixtures.md.
#include "near_domains.hpp"
#include <bitset>
#include <fstream>
#include <memory>
#include <random>
#include <unordered_map>

using namespace std;
namespace mixtures {
constexpr int Q = 840, N = 770, tot = 3360;
using Col = bitset<N>;
using Vec = bitset<Q>;
struct Test {
    int j[7]{};
};
vector<Test> query;
int ft[tot][2], loc[tot][4];
int L;
Col orig[Q];
using Key = array<uint16_t, 70>;
Key toggle[tot + 1];
int slot[70][14];
// In each cube, the four outgoing corners and first three incoming
// corners, two colours per corner, determine all 24 parities. Store
// those 14 bits for lookup, after restoring the dummy edges.
void data() {
    read_geometry();
    for (int c = 0; c < 70; c++)
        for (int i = 0; i < 24; i++) {
            int v;
            cin >> v;
            assert(0 <= v && v < Q);
            names[c][i] = v;
            if (i < 21 && i % 3 < 2)
                slot[c][2 * (i / 3) + i % 3] = v;
        }
    for (int c = 0; c < 70; c++)
        for (int j = 0; j < 24; j++) {
            const auto &e = links[c][j];
            assert(names[c][j] == names[e.cube][e.slot]);
        }
    for (int i = 0; i < tot; i++) {
        for (int b = 0; b < (i < Q ? 2 : 4); b++)
            cin >> loc[i][b];
        auto [c, j, p, q] = loc[i];
        assert(0 <= c && c < 70 && 0 <= j && j < 12);
        if (i >= Q)
            assert(0 <= p && p < 3 && 0 <= q && q < 3 && p != q);
        Changes d;
        if (i < Q)
            d.omitted = 1u << j;
        else
            d.special = j, d.in = p, d.out = q;
        auto parity = d.restored(0);
        unsigned k = 0;
        for (int t = 0; t < 7; t++)
            k |= ((parity >> (3 * t)) & 3u) << (2 * t);
        toggle[i][c] = k;
    }
    for (int i = 0; i < Q; i++)
        for (int j = 0; j < 4; j++) {
            int k;
            cin >> k;
            assert(0 <= k && k < N);
            orig[i].set(k);
        }
    for (auto &a : ft)
        cin >> a[0] >> a[1];
    vector<array<int, 6>> sh(184);
    for (int i = 0; i < 2688 + 1680; i++) {
        Test t;
        fill(begin(t.j), end(t.j), tot);
        for (int j = 0; j < (i < 2688 ? 5 : 6); j++)
            cin >> t.j[j];
        query.push_back(t);
    }
    for (auto &x : sh)
        for (auto &j : x)
            cin >> j;
    for (int i = 0; i < 2520; i++) {
        int g[Q];
        for (int &v : g)
            cin >> v;
        for (auto &x : sh) {
            Test t;
            for (int j = 0; j < 6; j++)
                t.j[j] = g[x[j]];
            t.j[6] = Q + i;
            query.push_back(t);
        }
    }
    cin >> L;
    assert(cin && L == 9959 && query.size() == 4368 + 2520 * 184);
}
Key compact(Vec v) {
    Key k{};
    for (int c = 0; c < 70; c++)
        for (int j = 0; j < 14; j++)
            k[c] |= v[slot[c][j]] << j;
    return k;
}
void xor_key(Key &a, const Key &b) {
    for (int i = 0; i < 70; i++)
        a[i] ^= b[i];
}
// Eliminate only the columns where the comparison permits a change.
// Track a particular solution and the unreduced residue for each
// omission or short group. The homogeneous flips are independent.
struct Space {
    Col rows[N];
    Vec coeff[N];
    Key part[tot + 1], base;
    vector<Key> delta;

    Vec ref;

    Col resid[tot + 1];
    Space(const string &a) {
        for (int i = 0; i < Q; i++)
            ref[i] = (a[i] - '0') >> 1;
        base = compact(ref);
        for (int i = 0; i < Q; i++)
            if (a[i] == '1' || a[i] == '2') {
                Col y = orig[i];
                Vec x;
                x.set(i);
                for (int k = 0; k < N; ++k)
                    if (y[k]) {
                        if (!rows[k][k]) {
                            rows[k] = y;
                            coeff[k] = x;
                            break;
                        }
                        y ^= rows[k], x ^= coeff[k];
                    }
                if (y.none())
                    delta.push_back(compact(x));
            }
        Vec flip[N];
        Col rem[N];
        for (int k = N - 1; k >= 0; k--) {
            if (!rows[k][k]) {
                rem[k].set(k);
                continue;
            }
            flip[k] = coeff[k];
            for (int r = k + 1; r < N; ++r)
                if (rows[k][r])
                    flip[k] ^= flip[r], rem[k] ^= rem[r];
        }
        for (int i = 0; i < tot; i++) {
            auto [u, v] = ft[i];
            part[i] = compact(flip[u] ^ flip[v]);
            xor_key(part[i], toggle[i]);
            resid[i] = rem[u] ^ rem[v];
        }
        part[tot] = {};
    }
};

// A 64-bit linear image of the residue speeds up rejection. Test
// *every* zero image with the full residue too. The result is exact.
void screen(const vector<string> &pairs) {
    mt19937_64 random(812);
    Word codes[N];
    for (auto &x : codes)
        x = random();
    for (int z = 0; z < L; z++) {
        auto s = make_unique<Space>(pairs[z]);
        Word tag[tot + 1]{};
        for (int i = 0; i < tot; i++)
            for (int k = 0; k < N; ++k)
                if (s->resid[i][k])
                    tag[i] ^= codes[k];
        cout << z << " " << s->delta.size();
        for (int h = 0; h < int(query.size()); ++h) {
            Word check = 0;
            for (int j : query[h].j)
                check ^= tag[j];
            if (check)
                continue;
            Col r;
            for (int j : query[h].j)
                r ^= s->resid[j];
            if (r.none())
                cout << " " << h;
        }
        cout << "\n";
    }
}
uint64_t fields, found;
struct Problem {
    Key base;
    Changes mods[70];
    int specs[7]{}, count = 0;
    Problem(Space &s, int h) {
        base = s.base;
        Col w;
        for (int i : query[h].j)
            if (i < tot) {
                xor_key(base, s.part[i]);
                w ^= s.resid[i];
                auto [c, j, p, q] = loc[i];
                auto &t = mods[c];
                if (!t.any())
                    specs[count++] = c;
                if (i < Q)
                    t.omitted |= 1u << j;
                else
                    t.special = j, t.in = p, t.out = q;
            }
        assert(w.none());
    }
};
unordered_map<unsigned long long, Domain> cache;
const Domain *mod_domain(Changes m, int k) {
    unsigned long long index =
        (((uint64_t(m.omitted) * 13 + (m.special + 1)) * 4 + (m.in + 1)) * 4 + (m.out + 1)) *
            signatures +
        k;
    auto [it, newkey] = cache.try_emplace(index);
    if (newkey)
        m.filter(table[k], m.restored(table[k].parity), it->second);
    return &it->second;
}
int perm[70]; // Original cube number to the current ordering.
// A second search excludes the whole table just found. This assertion
// is specific to these inputs. A second table would require enumeration.
void check_table(int z, int h, Word number) {
    exclude_reference = false;
    State work;
    for (int c = 0; c < 70; c++)
        work[c] = active[c]->all;
    Queue queue{(Mask(1) << 70) - 1};
    if (!search(work, queue))
        return;
    ++found;
    cout << "hit " << z << " " << h << " " << number;
    for (int c = 0; c < 70; c++) {
        auto &d = *active[c];
        int i = perm[c];
        cout << " " << active[i]->encoding[first(work[i])];
        for (int j = 0; j < 12; j++) {
            int low = bool(work[c] & d.slot[j].small);
            assert(!low || !(work[c] & ~d.slot[j].small));
            reference[c][j] = ((d.parity >> j) & 1) + 2 * (1 - low);
        }
    }
    cout << "\n";
    {
        exclude_reference = true;
        State w;
        for (int c = 0; c < 70; c++)
            w[c] = active[c]->all;
        if (search(w, queue)) {
            cerr << "Multiple tables " << z << " " << h << " " << number << endl;
            abort();
        }
    }
}
void raw(int z, int h, Space &s, Problem &prob) {
    auto q = prob.base;
    int count = prob.count;
    if (cache.size() > 400000)
        cache.clear();
    int d = s.delta.size();
    assert(d <= 25);
    for (unsigned k = 0; k < (1u << d); k++) {
        if (k)
            xor_key(q, s.delta[countr_zero(k)]);
        fields++;
        for (int c = 0; c < 70; c++)
            active[c] = &table[q[c]];
        bool ok = true;
        for (int j = 0; j < count; j++) {
            int c = prob.specs[j];
            active[c] = mod_domain(prob.mods[c], q[c]);
            if (!active[c]->all) {
                ok = false;
                break;
            }
        }
        if (ok)
            check_table(z, h, k ^ (k >> 1));
    }
}
// Split on one bell. Reindex the 70 front cubes so that 0 through
// 29 contain the given bell. Only the active set and links are permuted.
int oldindex[70];
array<array<Link, slots>, 70> originals;
void ordering(istream &f) {
    for (int j = 0; j < 70; j++) {
        f >> oldindex[j];
        assert(f && 0 <= oldindex[j] && oldindex[j] < 70);
        perm[oldindex[j]] = j;
    }
    for (int j = 0; j < 70; j++) {
        assert(oldindex[perm[j]] == j);
        links[perm[j]] = originals[j];
        for (auto &e : links[perm[j]])
            e.cube = perm[e.cube];
    }
}
template <int first, int last> bool partial() {
    State a;
    exclude_reference = false;
    for (int c = first; c < last; ++c) {
        const auto &v = *active[c];
        Mask m = v.all;
        for (int u = 0; u < 24; ++u) {
            int y = links[c][u].cube;
            if (first <= y && y < last)
                continue;
            assert((v.parity >> u) & 1);
            m &= v.slot[u].small;
        }
        if (!m)
            return false;
        a[c] = m;
    }
    return search<first, last>(a, Queue{(Mask(1) << last) - (Mask(1) << first)});
}
// Only when a bell crosses at count one in every completion.
// Enumerate the two halves with their internal matchings first, then
// combine every surviving pair, checking all singleton restrictions.
struct Thin {
    Key start;
    vector<Key> a, b;
    vector<Key> ok;
    Thin(Space &s) {
        start = s.base;
        for (const auto &x : s.delta) {
            bool u = false, v = false;
            for (int j = 0; j < 70; j++)
                if (x[j]) {
                    if (perm[j] < 30)
                        u = true;
                    else
                        v = true;
                }
            assert(u != v);
            (u ? a : b).push_back(x);
        }
        assert(a.size() <= 15);
        auto q = start;
        for (unsigned k = 0; k < (1u << a.size()); k++) {
            if (k)
                xor_key(q, a[countr_zero(k)]);
            for (int j = 0; j < 30; j++)
                active[j] = &table[q[oldindex[j]]];
            if (partial<0, 30>())
                ok.push_back(q);
        }
    }
    long long tests = 0, good = 0;
    bool check(const Key &q, Problem &p) {
        for (int j = 30; j < 70; j++)
            active[j] = &table[q[oldindex[j]]];
        for (int i = 0; i < p.count; i++) {
            int u = p.specs[i];
            assert(perm[u] >= 30);
            auto d = mod_domain(p.mods[u], q[u]);
            if (!d->all)
                return false;
            active[perm[u]] = d;
        }
        return partial<30, 70>();
    }
    // The two largest second halves receive an independently computed
    // list of possible parities instead of traversing the entire space.
    void one(int z, int h, Space &s, istream &f, bool imported) {
        Problem p(s, h);
        if (cache.size() > 300000)
            cache.clear();
        for (int c = 0; c < 30; c++)
            assert(p.base[oldindex[c]] == start[oldindex[c]]);
        vector<Key> list;
        if (imported) {
            int count;
            f >> count;
            assert(f && count >= 0);
            for (int j = 0; j < count; j++) {
                string x;
                f >> x;
                assert(f && x.size() == 840);
                Vec data;
                for (int i = 0; i < 840; i++)
                    data[i] = x[i] & 1;
                auto v = compact(data);
                for (int i : query[h].j)
                    if (i < tot)
                        xor_key(v, toggle[i]);
                assert(check(v, p));
                list.push_back(v);
            }
        } else {
            assert(b.size() <= 17);
            auto v = p.base;
            for (unsigned k = 0; k < (1u << b.size()); k++) {
                if (k)
                    xor_key(v, b[countr_zero(k)]);
                if (check(v, p))
                    list.push_back(v);
                ++tests;
            }
        }
        good += list.size();
        Word id = 0;
        for (auto &q : list) {
            for (int j = 30; j < 70; j++)
                active[j] = &table[q[oldindex[j]]];
            for (int i = 0; i < p.count; i++) {
                int u = p.specs[i];
                active[perm[u]] = mod_domain(p.mods[u], q[u]);
            }
            for (auto &t : ok) {
                ++fields;
                for (int j = 0; j < 30; j++)
                    active[j] = &table[t[oldindex[j]]];
                check_table(z, h, id++);
            }
        }
    }
};

void batches(const vector<string> &pairs, istream &f) {
    originals = links;
    int m;
    f >> m;
    assert(f);
    for (int j = 0; j < m; j++) {
        int z, dim, n, mode;
        f >> z >> dim >> n >> mode;
        assert(f && 0 <= z && z < L && dim >= 0 && dim <= 41 && mode >= 0 && mode <= 2);
        links = originals;
        for (int i = 0; i < 70; ++i)
            perm[i] = i;
        fields = nodes = found = 0;
        auto s = make_unique<Space>(pairs[z]);
        assert(int(s->delta.size()) == dim);
        unique_ptr<Thin> side;
        if (mode) {
            ordering(f);
            side = make_unique<Thin>(*s);
        }
        for (int i = 0; i < n; i++) {
            int h;
            f >> h;
            assert(f && h >= 0 && h < int(query.size()));
            if (mode)
                side->one(z, h, *s, f, mode == 2);
            else {
                Problem problem(*s, h);
                raw(z, h, *s, problem);
            }
        }
        cout << "complete " << z << " " << dim << " " << n << " " << fields << " " << nodes << " "
             << found << " 0";
        if (mode)
            cout << " " << side->a.size() << " " << side->b.size() << " " << side->ok.size() << " "
                 << side->tests << " " << side->good;
        cout << endl;
    }
    string extra;
    assert(!(f >> extra));
}
} // namespace mixtures

int main(int argc, char **argv) {
    using namespace mixtures;
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 2);
    data();
    vector<string> pairs(L);
    for (int z = 0; z < L; z++) {
        int i, j, k;
        cin >> i >> j >> k >> pairs[z];
        assert(cin && pairs[z].size() == Q && pairs[z].find_first_not_of("0123") == string::npos);
    }
    if (string(argv[1]) == "--screen")
        screen(pairs);
    else {
        ifstream f(argv[1]);
        batches(pairs, f);
    }
}
