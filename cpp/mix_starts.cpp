// Two tests of unions of permissible starts. See mixing-starts.md.
// The only acceptance at a leaf of the full search is a known count
// vector or a restriction to a single known catalogue.
#include "singleton_joints.hpp"
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <unordered_map>

namespace {
using namespace std;
using Masks = array<unsigned char, 840>;
using Transform = array<unsigned short, 2520>;
constexpr int order = 5040;
array<string, order> label;
unordered_map<string, int> label_index;
array<Transform, order> perm;
#ifdef ERIN_POOLED
constexpr int parents=35;
#else
constexpr int parents=60;
#endif
vector<int> family[parents+1], stabilizer[parents+1];
Masks original[parents+1];
set<Masks> known;
long long nodes, probes;
#ifdef ERIN_POOLED
bool pairing=false;
#endif

Masks image(int k, int g) {
    Masks result{};
    for (int u : family[k]) {
        int r = perm[g][u];
        result[r/3] |= 1 << (r%3);
    }
    return result;
}

int compose(int g, int h) {
    string q = label[h];
    for (char& c : q) c = label[g][c-'1'];
    return label_index.at(q);
}

void input() {
    read_joints();
    unordered_map<string, int> code;
    string rows[2520];
    for (int r = 0; r < 2520; ++r) {
        cin >> rows[r];
        code.emplace(rows[r], r);
    }
    for (int g = 0; g < order; ++g) {
        int reverse;
        cin >> label[g] >> reverse;
        label_index.emplace(label[g], g);
        for (int i = 0; i < 2520; ++i) {
            auto r = rows[i];
            if (reverse) {
                swap(r[1], r[2]);
                swap(r[3], r[4]);
                swap(r[5], r[6]);
            }
            for (char& c : r) c = label[g][c-'1'];
            perm[g][i] = code.at(r);
        }
    }
    assert(label_index.size() == order && label[0] == "1234567");
    for (int q = 0; q < parents; ++q) {
        int k, n;
        cin >> k >> n;
        assert(cin && k > 0 && k <= parents && family[k].empty());
        family[k].resize(n);
        for (int& r : family[k]) cin >> r;
        array<int, 840> starts;
        for (int& r : starts) cin >> r;
        original[k] = image(k, 0);
        for (int g = 0; g < order; ++g) {
            if (image(k, g) == original[k]) stabilizer[k].push_back(g);
            Masks counts{};
            for (int i : starts) ++counts[other[perm[g][i]][0].list];
            known.insert(counts);
        }
    }
#ifdef ERIN_POOLED
    // The extra 210 are individually impossible by the eight-corner
    // test in other_designs.py, so they also close a branch.
    assert(cin && known.size() == 8511);
#else
    assert(cin && known.size() == 8301);
#endif
}

unsigned possible(const JointState& u, int i) {
    return 7u & ~(u.fixed[840+i] >> 6);
}

bool full(JointState& u, const Masks& a, const Masks& b) {
    ++nodes;
    if (!u.propagate()) return true;
    int tag[840];
    bool complete = true;
    Masks counts{};
    for (int j = 0; j < 840; ++j) {
        unsigned n = sizes[0][u.fixed[j]];
        if (has_single_bit(n)) {
            counts[j] = countr_zero(n);
            tag[j] = 0;
        } else {
            complete = false;
            tag[j] = 1 + popcount(unsigned(u.fixed[j]))/2;
        }
    }
#ifdef ERIN_POOLED
    if (complete && known.contains(counts)) return true;
#else
    if (complete) return known.contains(counts);
#endif

    auto weight = [&](int i, unsigned m) {
        int sum = 0;
        for (; m; m &= m-1) {
            int p = 3*i+countr_zero(m);
            for (auto e : other[p]) sum += tag[e.list];
        }
        return sum;
    };
    // Prefer disagreements at tightly constrained joints. Only the
    // order of trying alternatives depends on this score.
    bool outside_a = false, outside_b = false;
    int best = -1, position = -1;
    for (int i = 0; i < 840; ++i) {
        unsigned c = possible(u, i);
        bool x = (c & ~a[i]) != 0, y = (c & ~b[i]) != 0;
        outside_a |= x;
        outside_b |= y;
        if (has_single_bit(c)) continue;
        int w = weight(i, c);
        int score = 2*(x+y) + (a[i] & b[i] ? 0 : 4) + (popcount(c) == 2 ? 2 : 0);
        if (w) score += 16+w;
        if (score > best) {
            best = score;
            position = i;
        }
    }
#ifndef ERIN_POOLED
    if (!outside_a || !outside_b) return true;
#else
    // For pooled inputs this shortcut requires the individual
    // calculation at the very same set of rows.
    if (pairing && (!outside_a || !outside_b)) return true;
    if (position < 0) {
        assert(complete && !known.contains(counts));
        cout << "new ";
        for (int i=0;i<840;++i) cout << countr_zero(possible(u,i));
        cout << endl;
        return false;
    }
#endif
    assert(position >= 0);
    // A failed single choice can be excluded unconditionally here.
    if (nodes > 10) {
        for (int i = 0; i < 840; ++i) {
            unsigned c = possible(u, i);
            if (has_single_bit(c) || !weight(i,c)) continue;
            for (; c; c &= c-1) {
                JointState v = u;
                v.choose(i, countr_zero(c));
                ++probes;
                if (!v.propagate()) {
                    u.exclude(i, countr_zero(c));
                    return full(u, a, b);
                }
            }
        }
    }
    for (unsigned c = possible(u, position); c; c &= c-1) {
        JointState v = u;
        v.choose(position, countr_zero(c));
        if (!full(v, a, b)) return false;
    }
    return true;
}

// In the 5,002 case the six omitted suffixes and one partial six
// have separately prescribed incoming and outgoing indicators.
int incoming, outgoing, omitted[6], arcs[4096];
bool special[840];

void short_input() {
    for (int i = 0, r; i < 869; ++i) {
        cin >> r;
        original[0][r/3] |= 1 << (r%3);
    }
    for (int& s : omitted) {
        cin >> s;
        special[s] = true;
    }
    cin >> incoming >> outgoing;
    assert(cin && incoming/3 == outgoing/3);
    special[incoming/3] = true;
    stabilizer[0] = {0};
    // Source i may use plain target i or bob target i+1 modulo 3.
    for (int a = 0; a < 27; ++a) {
        int selected = 0, edges = 0, k = a;
        for (int i = 0; i < 3; ++i, k /= 3) {
            if (k%3 == 0) continue;
            int call = k%3-1, j = 3 + (i+call)%3;
            if (selected & (1 << j)) {
                selected = -1;
                break;
            }
            selected |= (1 << i) | (1 << j);
            edges |= 1 << (2*i+call);
        }
        if (selected < 0) continue;
        int mask = selected + 64*(63^selected);
        for (int s = mask; s; s = (s-1)&mask) arcs[s] |= edges;
        arcs[0] |= edges;
    }
}

struct Edges {
    int n = 0, to[6];
    void add(int j) { assert(n < 6); to[n++] = j; }
};

int reachable(const Edges* graph) {
    bool seen[840]{};
    int order[840], n = 1;
    order[0] = incoming/3;
    seen[order[0]] = true;
    for (int k = 0; k < n; ++k) {
        auto& e = graph[order[k]];
        for (int j = 0; j < e.n; ++j) {
            int t = e.to[j];
            if (!seen[t]) {
                seen[t] = true;
                order[n++] = t;
            }
        }
    }
    return n;
}

bool connected(const JointState& u) {
    Edges f[840], b[840];
    for (int j = 0; j < 840; ++j) {
        for (unsigned a = arcs[u.fixed[j]]; a; a &= a-1) {
            int i = countr_zero(a);
            int r = joint[j][i/2]/3, t = joint[j][3+(i/2+i%2)%3]/3;
            f[r].add(t);
            b[t].add(r);
        }
    }
    return reachable(f) == 834 && reachable(b) == 834;
}

bool survives(JointState v) {
    if (!v.propagate() || !connected(v)) return false;
    bool changed = true;
    while (changed) {
        changed = false;
        for (int s = 0; s < 840; ++s) {
            if (special[s] || (v.fixed[840+s]&7)) continue;
            for (unsigned c = possible(v, s); c; c &= c-1) {
                JointState w = v;
                w.choose(s, countr_zero(c));
                ++probes;
                if (w.propagate() && connected(w)) continue;
                v.exclude(s, countr_zero(c));
                if (!v.propagate()) return false;
                changed = true;
                break;
            }
        }
    }
    return true;
}

bool test(const Masks& a, const Masks& b, bool partial) {
    JointState u;
    for (int s = 0; s < 840; ++s) {
        if (special[s]) {
            // Set all six incident bits before any propagation.
            for (int r = 3*s; r < 3*s+3; ++r) {
                auto p = other[r][0], q = other[r][1];
                u.add(p.list, p.position + (r == outgoing ? 0 : 6));
                u.add(q.list, q.position + (r == incoming ? 0 : 6));
            }
            continue;
        }
        unsigned m = a[s] | b[s];
        assert(m);
        if (has_single_bit(m)) u.preset(s, countr_zero(m));
        else if (m != 7) u.exclude(s, countr_zero(7u^m));
    }
    if (!partial) return full(u, a, b);
    assert(u.propagate()); // the printed example is always feasible
    for (int s = 0; s < 840; ++s) {
        if (special[s]) continue;
        for (unsigned c = possible(u, s) & ~a[s]; c; c &= c-1) {
            int i = countr_zero(c);
            JointState v = u;
            v.choose(s, i);
            ++nodes;
            if (survives(v)) return false;
            u.exclude(s, i);
            assert(u.propagate());
        }
    }
    return true;
}
} // namespace

int main(int argc, char** argv) {
    assert(argc == 4);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    input();
    bool partial = string(argv[1]) == "short";
#ifdef ERIN_POOLED
    assert(!partial);
    pairing = string(argv[1]) != "individual";
#endif
    if (partial) short_input();
    int first = stoi(argv[2]), last = stoi(argv[3]);
    for (int j = first; j <= last; ++j) {
        for (int i = partial ? 0 : 1; i <= (partial ? 0 : j); ++i) {
#ifdef ERIN_POOLED
            if (!pairing && i!=j) continue;
#endif
            bool seen[order]{};
            int trials = 0;
            long long branches = 0;
            probes = 0;
            for (int g = 0; g < order; ++g) {
                if (seen[g]) continue;
                for (int l : stabilizer[i]) {
                    int lg = compose(l, g);
                    for (int r : stabilizer[j]) seen[compose(lg, r)] = true;
                }
                assert(seen[g]);
                nodes = 0;
                ++trials;
                if (!test(original[i], image(j, g), partial)) {
                    cerr << "Unresolved " << i << ' ' << j << ' ' << label[g] << endl;
                    return 1;
                }
                branches += nodes;
#ifdef ERIN_POOLED
                if (!pairing) break;
#endif
            }
            cout << "checked " << i << ' ' << j << ' ' << stabilizer[i].size()
                 << ' ' << stabilizer[j].size() << ' ' << trials << ' '
                 << branches << ' ' << probes << endl;
        }
    }
}
