// Test every field in an affine family at length 5,002.
// Input and witness checks in near_actions.py. Build without NDEBUG.
#include "near_domains.hpp"
#include <array>
#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

using namespace std;
namespace {
constexpr Mask all_cubes = (Mask(1) << cubes)-1;
array<Changes,cubes> base;
struct Cut {
    int edge, in, out;
};
vector<Cut> sites_for_short;
int special;
unsigned long long partial_hits, tested, hits;
Mask unaltered;

int key(unsigned m) {
    int k = 0;
    for (int j = 0; j < 7; ++j)
        k |= ((m >> (3*j)) & 3u) << (2*j);
    return k;
}

// The ordinary key includes colour zero at an omitted edge and
// the incoming colour at the outgoing end of the short edge.
void restore(const Changes& ch, int id, Domain& reduced) {
    const unsigned difference = ch.restored(0);
    const auto& original = table[id ^ key(difference)];
    unsigned actual = original.parity ^ difference;
    assert(key(actual) == id);
    ch.filter(original, actual, reduced);
}

void geometry() {
    read_geometry();
    unaltered = all_cubes;
    for (int i = 0; i < 6; ++i) {
        int c, e;
        cin >> c >> e;
        assert(cin && 0 <= c && c < cubes && 0 <= e && e < 12 && !base[c].any());
        base[c].omitted = 1u << e;
        unaltered ^= Mask(1) << c;
    }
    int n;
    cin >> n;
    assert(cin && (n == 11 || n == 12));
    for (int i = 0; i < n; ++i) {
        int c, e, a, b;
        cin >> c >> e >> a >> b;
        if (!i) special = c;
        assert(cin && c == special && 0 <= c && c < cubes && 0 <= e && e < 12);
        assert(0 <= a && a < 3 && 0 <= b && b < 3 && a != b);
        assert(!(base[c].omitted >> e & 1));
        sites_for_short.push_back({e,a,b});
    }
    unaltered &= ~(Mask(1)<<special);
    for (int c = 0; c < cubes; ++c) {
        for (int i = 0; i < 12; ++i)
            if ((unaltered >> links[c][i].cube) & 1) internal[c] |= 1u << i;
    }
}

void exact(int task, Word number, const Field& v) {
    State root;
    for (int c = 0; c < cubes; ++c) {
        active[c] = nullptr;
        if ((unaltered >> c) & 1) {
            active[c] = &table[v[c]];
            root[c] = active[c]->all;
        } else {
            root[c] = 0;
        }
    }
#if !defined(ERIN_DIRECT) && !defined(ERIN_UNION)
    // Forget all changed cubes at once. Hitting the node limit counts as
    // a success here, so it always triggers the unabridged test.
    State relaxed = root;
    partial_limit = nodes + 64;
    if (!search<0,cubes,true>(relaxed, Queue{unaltered})) return;
#endif
    ++partial_hits;
    array<Domain,7> disk;
    int changed = 0;
    for (int c = 0; c < cubes; ++c) {
        if (!base[c].any() || c == special) continue;
        Domain& d = disk[changed++];
        restore(base[c], v[c], d);
        if (!d.all) return;
        active[c] = &d;
        root[c] = d.all;
    }
    active[special] = nullptr;
    // The same five or six missing cubes serve every possible short site.
    if (!propagate<0,cubes,true>(root, Queue{all_cubes ^ (Mask(1)<<special)})) return;
    for (int i = 0; i < int(sites_for_short.size()); ++i) {
        auto [e,a,b] = sites_for_short[i];
        Changes ch = base[special];
        ch.special = e;
        ch.in = a;
        ch.out = b;
        auto& d = disk[changed];
        restore(ch, v[special], d);
        if (!d.all) continue;
        active[special] = &d;
        State initial = root;
        initial[special] = d.all;
        for (auto& s : initial.sent) s = 0;
        ++tested;
        State hit = initial;
        if (!search(hit, Queue{all_cubes})) continue;
        ++hits;
        cout << "hit " << task << " " << number << " " << i;
        for (int c = 0; c < cubes; ++c) {
            const auto& src = *active[c];
            int k = first(hit[c]);
            cout << " " << src.encoding[k];
            for (int j = 0; j < 12; ++j)
                reference[c][j] = int((src.parity >> j)&1) +
                                  (src.slot[j].small >> k & 1 ? 0 : 2);
        }
        cout << endl;
        // Look for another table of integers at exactly these parities.
        exclude_reference = true;
        if (search(initial, Queue{all_cubes})) {
            cout << "additional " << task << " " << number << " " << i;
            for (int c = 0; c < cubes; ++c)
                cout << " " << active[c]->encoding[first(initial[c])];
            cout << endl;
            exit(3);
        }
        exclude_reference = false;
    }
}
#ifdef ERIN_UNION
// Join the lists of local colourings for the eleven possible positions of
// the short group. They have the same parities. Keeping a duplicate here
// only means two different cuts use the same local choices elsewhere.
void append(Domain& dest, const Domain& src) {
    if (!src.all) return;
    if (dest.all) assert(dest.parity == src.parity);
    unsigned shift = dest.encoding.size();
    assert(shift + src.encoding.size() <= 128);
    dest.parity = src.parity;
    dest.common = !dest.all ? src.common : (dest.common & src.common);
    dest.all |= src.all << shift;
    for (int i = 0; i < slots; ++i) {
        dest.slot[i].small |= src.slot[i].small << shift;
        for (int t = 0; t < 3; ++t)
            dest.slot[i].singleton[t] |= src.slot[i].singleton[t] << shift;
    }
    dest.encoding.insert(dest.encoding.end(), src.encoding.begin(), src.encoding.end());
    dest.excluded.insert(dest.excluded.end(), src.excluded.begin(), src.excluded.end());
}

unique_ptr<Domain> masks[cubes][signatures];
unique_ptr<vector<Domain>> joined[signatures];
const vector<Domain>& combine_cuts(int id) {
    auto& cached = joined[id];
    if (!cached) {
        cached = make_unique<vector<Domain>>();
        Domain tmp;
        for (const auto& cut : sites_for_short) {
            Changes ch = base[special];
            ch.special = cut.edge;
            ch.in = cut.in;
            ch.out = cut.out;
            restore(ch, id, tmp);
            if (!tmp.all) continue;
            if (cached->empty() || cached->back().encoding.size()+tmp.encoding.size() > 128)
                cached->emplace_back();
            append(cached->back(), tmp);
        }
    }
    return *cached;
}

bool possible(const Field& v) {
    State root;
    for (int c = 0; c < cubes; ++c) {
        if (c == special) {
            root[c] = 0;
            continue;
        }
        int k = v[c];
        if (!base[c].any()) {
            active[c] = &table[k];
        } else {
            auto& cached = masks[c][k];
            if (!cached) {
                cached = make_unique<Domain>();
                restore(base[c], k, *cached);
            }
            active[c] = cached.get();
            if (!active[c]->all) return false;
        }
        root[c] = active[c]->all;
    }
    for (const Domain& d : combine_cuts(v[special])) {
        active[special] = &d;
        State test = root;
        test[special] = d.all;
        if (search(test, Queue{all_cubes})) return true;
    }
    return false;
}
#endif

void trial(int task, Word number, const Field& v) {
#ifdef ERIN_UNION
    // Only a negative result prunes. On success check every site separately.
    if (!possible(v)) return;
#endif
    exact(task, number, v);
}
} // namespace

#ifndef ERIN_PAIRED
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    geometry();
    int task, d;
    while (cin >> task >> d) {
        assert(0 <= d && d <= 40);
        auto start = chrono::steady_clock::now();
        nodes = leaves = hits = partial_hits = tested = 0;
        Field v = get_field();
        vector<Field> w(d);
        for (auto& row : w) row = get_field();
        Word limit = Word(1)<<d;
        for (Word i = 0; i < limit; ++i) {
            if (i) {
                const auto& u = w[countr_zero(i)];
                for (int k = 0; k < cubes; ++k) v[k] ^= u[k];
            }
            trial(task, i^(i>>1), v);
        }
        cout << "complete " << task << " " << limit << " " << partial_hits
             << " " << tested << " " << hits << " " << nodes << " "
             << chrono::duration<double>(chrono::steady_clock::now()-start).count()
             << endl;
    }
    assert(cin.eof());
}
#endif
