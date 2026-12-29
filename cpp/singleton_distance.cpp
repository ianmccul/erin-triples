// Omit five of the thirty triples through one bell. See singleton-sets.md.
// Use singleton_distance.py. The two families use different reductions
// of exactly the same pair and triple tables.
#include "singleton_tables.hpp"
#include "singleton_joints.hpp"

namespace {
using Mask = std::uint64_t;
int low[30], high[30], slot[840], goal[840], sample[840];
int centre[12], local[pairs];
State base;
Table cache[12][32];
long long branches, trials;

bool settled(const JointState& u) {
    for (int j = 0; j < 840; ++j)
        if (sizes[type[j]][u.fixed[j]] != (1 << goal[j])) return false;
    return true;
}

// True means either a contradiction, or that every surviving completion
// has the prescribed counts. Probes never assume the sample is present.
bool certify(JointState& u) {
    ++trials;
    if (!u.propagate() || settled(u)) return true;
    bool changed = true;
    while (changed) {
        changed = false;
        for (int s = 0; s < 840; ++s) {
            if (!u.fixed[840+s] || (u.fixed[840+s] & 7)) continue;
            for (int a = 0; a < 3; ++a) {
                if (a == sample[s] || (u.fixed[840+s] & (64 << a))) continue;
                JointState v = u;
                v.choose(s, a);
                if (!v.propagate()) {
                    u.exclude(s, a);
                    if (!u.propagate()) return true;
                    changed = true;
                    break;
                }
            }
        }
        if (settled(u)) return true;
    }

    // A wrong count may be eliminated even if the surviving local
    // words do not yet force any individual indicator.
    changed = true;
    while (changed) {
        changed = false;
        bool done = true;
        for (int j = 0; j < 840; ++j) {
            if (sizes[type[j]][u.fixed[j]] == (1 << goal[j])) continue;
            int yes = 0, no = 0;
            for (int w : choices[type[j]]) {
                int full = w + 64*(63 ^ w);
                if ((full & u.fixed[j]) != u.fixed[j]) continue;
                JointState v = u;
                for (int i = 0; i < 6; ++i) {
                    int r = joint[j][i];
                    if (w >> i & 1) v.choose(r/3, r%3);
                    else v.exclude(r/3, r%3);
                }
                if (v.propagate()) {
                    yes |= w;
                    no |= 63 ^ w;
                    if (std::popcount(unsigned(w & 7)) != goal[j]) done = false;
                }
            }
            if (!(yes | no)) return true;
            for (int i = 0; i < 6; ++i) if (!(u.fixed[j] & (65 << i))) {
                int r = joint[j][i];
                if (!(yes >> i & 1)) {
                    u.exclude(r/3, r%3);
                    changed = true;
                }
                if (!(no >> i & 1)) {
                    u.choose(r/3, r%3);
                    changed = true;
                }
            }
            if (!u.propagate()) return true;
        }
        if (done || settled(u)) return true;
    }
    return false;
}

State omit(int missing) {
    State s = base;
    for (int t = 0; t < 30; ++t) if (missing >> t & 1) {
        s.count[pairs+t] = -1;
        for (int k : {1, 2}) {
            int e = edge[pairs+t][k];
            s.mask[e/5] &= ~(1 << (e%5));
        }
    }
    for (int j = 0; j < 840; ++j) {
        int t = triple[j];
        if (t >= 30 || (missing >> t & 1)) type[j] = 0;
        else if (low[t] >> slot[j] & 1) type[j] = 3;
        else type[j] = (high[t] >> slot[j] & 1) ? 0 : 1;
    }
    for (int i = 0; i < 12; ++i) {
        int p = centre[i];
        auto& table = cache[i][s.mask[p]];
        if (table.tuples.empty()) {
            assert(build_pair(p, s));
            std::swap(table, tables[p]);
            assert(!table.tuples.empty());
        }
        s.count[p] = table.order.size();
    }
    return s;
}

// For B, propagate agreement on all non-omitted words, retaining all
// choices at once. A suffix is restricted to the intersection of the
// sets of trits at its appearances in the surviving triple tables.
bool check_b(int missing) {
    State s = omit(missing);
    Queue q;
    for (int i = 0; i < 12; ++i) {
        int p = centre[i];
        std::swap(tables[p], cache[i][s.mask[p]]);
        q.push(p);
    }
    assert(q.reduce(s));
    for (int i = 0; i < 12; ++i) {
        int p = centre[i];
        std::swap(tables[p], cache[i][s.mask[p]]);
    }

    int allowed[840];
    std::fill(allowed, allowed+840, 7);
    for (int t = 0; t < 30; ++t) if (!(missing >> t & 1)) {
        for (int k = 0; k < 3; ++k) {
            int e = edge[pairs+t][k], p = e/5, i = e%5;
            int possible[5][2]{};
            for (int h = 0; h < s.length[e]; ++h) {
                int u = values[e][h];
                for (int j = 0; j < 5; ++j) if (j != i) {
                    int x = starts[p][i][u][j];
                    possible[j][0] |= 1 << (x/3);
                    possible[j][1] |= 1 << (x%3);
                }
            }
            for (int j = 0; j < 5; ++j) if (j != i) {
                allowed[20*p+4*i+j-(j > i)] &= possible[j][0];
                allowed[20*p+4*j+i-(i > j)] &= possible[j][1];
            }
        }
    }
    JointState u;
    for (int i = 0; i < 840; ++i) {
        assert(allowed[i]);
        for (int a = 0; a < 3; ++a)
            if (!(allowed[i] >> a & 1)) u.exclude(i, a);
    }
    return certify(u);
}

// For A, branch on the twelve ordered pairs. Compatibility is the
// projection of a triple table onto the two pairs that contain 1.
// The third pair is unrestricted here. The positions in values[] are
// constant during A, since that search never deletes labels in place.
struct Link {
    int place, neighbour, other_place;
    vector<Mask> support;
};
struct Domain {
    int width = 0, size = 0;
    vector<Link> links;
    vector<Word> indices;
    vector<array<signed char, 20>> trits;
};
Domain memo[12][32];
Domain* current[12];
const Mask* supports[12][5];
int assignment[12];
vector<Mask> pool[13][12];
struct View { const Mask* data; int n; };

Domain& prepare(int i, int mask) {
    auto& d = memo[i][mask];
    if (d.width) return d;
    int p = centre[i];
    const auto& rows = cache[i][mask].tuples;
    d.size = rows.size();
    d.width = (d.size+63)/64;
    d.indices.resize(d.size);
    d.trits.resize(d.size);
    for (auto& w : d.trits) w.fill(-1);
    for (int a = 0; a < 5; ++a) if (mask >> a & 1) {
        int e = 5*p+a, t = endpoint[e][1];
        int k = edge[t][1] == e ? 1 : 2;
        assert(edge[t][k] == e);
        int f = edge[t][3-k];
        auto& link = d.links.emplace_back();
        link.place = a;
        link.neighbour = local[f/5];
        link.other_place = f%5;
        link.support.resize(d.width*base.length[f]);
        vector<vector<int>> compatible(base.length[e]);
        for (auto w : tables[t].tuples)
            compatible[position[e][w[k]]].push_back(position[f][w[3-k]]);
        for (int j = 0; j < d.size; ++j) {
            int label = rows[j][a], index = position[e][label];
            d.indices[j][a] = index;
            for (int y : compatible[index])
                link.support[y*d.width+j/64] |= Mask{1} << (j%64);
            for (int b = 0; b < 5; ++b) if (b != a) {
                int x = starts[p][a][label][b];
                d.trits[j][4*a+b-(b > a)] = x/3;
                d.trits[j][4*b+a-(a > b)] = x%3;
            }
        }
    }
    return d;
}

bool forced(int remaining) {
    JointState u;
    for (int i = 0; i < 12; ++i) if (!(remaining >> i & 1)) {
        const auto& w = current[i]->trits[assignment[i]];
        for (int j = 0; j < 20; ++j)
            if (w[j] >= 0) u.preset(20*centre[i]+j, w[j]);
    }
    return certify(u);
}

int intersect(Mask* __restrict out, const Mask* __restrict a, const Mask* __restrict b, int n) {
    int total = 0;
    for (int i = 0; i < n; ++i) {
        out[i] = a[i] & b[i];
        total += std::popcount(out[i]);
    }
    return total;
}

bool prove(int remaining, array<View, 12> active, int depth) {
    if (!remaining) return forced(0);
    int p = std::countr_zero(unsigned(remaining));
    for (int v = remaining; v; v &= v-1) {
        int i = std::countr_zero(unsigned(v));
        if (active[i].n < active[p].n) p = i;
    }
    if (depth >= 9 && active[p].n > 1 && forced(remaining)) return true;
    int next = remaining ^ (1 << p);
    auto child = active;
    for (int j = 0; j < current[p]->width; ++j) {
        for (auto v = active[p].data[j]; v; v &= v-1) {
            ++branches;
            int z = j*64+std::countr_zero(v);
            assignment[p] = z;
            bool ok = true;
            for (const auto& link : current[p]->links) if (next >> link.neighbour & 1) {
                int b = link.neighbour, n = current[b]->width;
                int index = current[p]->indices[z][link.place];
                Mask* to = pool[depth+1][b].data();
                int left = intersect(to, active[b].data, supports[p][link.place]+index*n, n);
                if (!left) {
                    ok = false;
                    break;
                }
                child[b] = {to, left};
            }
            if (ok && !prove(next, child, depth+1)) return false;
        }
    }
    return true;
}

bool check_a(int missing) {
    State s = omit(missing);
    array<View, 12> active;
    for (int i = 0; i < 12; ++i) {
        auto& d = prepare(i, s.mask[centre[i]]);
        current[i] = &d;
        for (const auto& link : d.links)
            supports[link.neighbour][link.other_place] = link.support.data();
        for (auto& row : pool) row[i].resize(d.width);
        auto& a = pool[0][i];
        std::fill(a.begin(), a.end(), ~Mask{0});
        if (d.size%64) a.back() = (Mask{1} << (d.size%64))-1;
        active[i] = {a.data(), d.size};
    }
    return prove(4095, active, 0);
}

void load_family() {
    base = State{};
    std::fill(base.count, base.count+sites, -1);
    std::fill(base.mask, base.mask+pairs, 31);
    std::fill(local, local+pairs, -1);
    for (auto& row : cache) for (auto& entry : row) entry.clear();
    int n = 0;
    for (int t = 0; t < 30; ++t) {
        cin >> low[t] >> high[t];
        build_triple(t, low[t], high[t], base);
        for (int k : {1, 2}) {
            int p = edge[t+pairs][k]/5;
            if (local[p] < 0) {
                assert(n < 12);
                centre[n] = p;
                local[p] = n++;
            }
        }
    }
    assert(n == 12);
    for (int j = 0; j < 840; ++j) cin >> slot[j] >> goal[j];
    for (int& s : sample) cin >> s;
    assert(cin);
}
} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_geometry();
    read_joints();
    for (;;) {
        int label, n;
        cin >> label;
        assert(cin);
        if (!label) return 0;
        cin >> n;
        assert(label == 141 || label == 331 || label == 334);
        load_family();
        branches = trials = 0;
        for (int i = 1; i <= n; ++i) {
            int missing;
            cin >> missing;
            assert(cin && std::popcount(unsigned(missing)) == (label == 334 ? 0 : 5));
            if (!(label == 141 ? check_a(missing) : check_b(missing))) {
                cout << "undecided " << label << ' ' << missing << std::endl;
                return 1;
            }
            if (i % 5000 == 0) cout << "progress " << label << ' ' << i << std::endl;
        }
        cout << "complete " << label << ' ' << n << ' ' << branches << ' ' << trials << std::endl;
    }
}
