// Can a projected full count vector be used for a 5,002 after six deductions?
// Input and audit in six_additions.py. Always keep assertions enabled.
#include "near_domains.hpp"
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <vector>

using namespace std;

namespace {
constexpr int labels = 840;
struct Place {
    int at[labels];
    int test[6];
    // Fourteen parity bits suffice to look up a cube of full counts.
    int quick[5][slots];
};
struct Hole { int cube, edge, colour; };
struct Cut { int cube, edge, entry, exit; };
array<Hole, 6> holes;
array<Cut, 11> cuts;
array<int, 6> extras;
array<int, labels> correction{};
bool five;
array<Changes, cubes> missing;
array<Domain, cubes> temporary;
Mask required[5][signatures];
uint64_t fields, trials, positive, insertable, intact, hits;
int n;

int key_of(unsigned bits) {
    int key = 0;
    for (int i = 0; i < 7; ++i) key |= ((bits >> (3*i)) & 3u) << (2*i);
    return key;
}

vector<Place> prepare() {
    read_geometry();
    for (auto& row : names)
        for (int& x : row) {
            cin >> x;
            assert(0 <= x && x < labels);
        }
    for (int c = 0; c < cubes; ++c)
        for (int i = 0; i < slots; ++i) {
            auto e = links[c][i];
            assert(names[c][i] == names[e.cube][e.slot]);
        }
    if (five) {
        for (int i = 0; i < 3; ++i) {
            int q, d;
            cin >> q >> d;
            assert(cin && 0 <= q && q < labels && !correction[q] && abs(d) == 1);
            correction[q] = d;
        }
    } else {
        for (int& q : extras) {
            cin >> q;
            assert(0 <= q && q < labels && !correction[q]);
            correction[q] = 1;
        }
    }
    for (auto& [c, e, a] : holes) {
        int pos;
        cin >> c >> pos;
        assert(0 <= c && c < cubes && 0 <= pos && pos < 36 && !missing[c].omitted);
        e = pos/3;
        a = pos%3;
        missing[c].omitted = 1u << e;
    }
    for (auto& [c, e, a, b] : cuts) {
        cin >> c >> e >> a >> b;
        assert(c == cuts.front().cube && 0 <= c && c < cubes && 0 <= e && e < 12);
        assert(a != b && 0 <= a && a < 3 && 0 <= b && b < 3);
        assert(missing[c].omitted && !(missing[c].omitted >> e & 1));
    }
    // On five cubes an ordinary colour can be put back at the hole.
    // Precompute just this necessary test. The final search allows all starts.
    int special = cuts.front().cube;
    for (int j = 0; j < 6; ++j)
        if (holes[j].cube == special) {
            swap(holes[j],holes.back());
            break;
        }
    assert(holes.back().cube == special);
    for (int j = 0; !five && j < 5; ++j) {
        int power = 1;
        for (int i = 0; i < holes[j].edge; ++i) power *= 3;
        for (int k = 0; k < signatures; ++k) {
            const auto& codes = table[k].encoding;
            for (int i = 0; i < int(codes.size()); ++i)
                if (codes[i]/power % 3 == holes[j].colour)
                    required[j][k] |= Mask(1) << i;
        }
    }
    int count;
    cin >> n >> count;
    assert(cin && 0 < n && n <= labels && 0 < count);
    vector<Place> places(count);
    for (Place& p : places) {
        for (int& i : p.at) {
            cin >> i;
            assert(cin && 0 <= i && i < n);
        }
        if (five) continue;
        for (int j = 0; j < 6; ++j) p.test[j] = p.at[extras[j]];
        for (int j = 0; j < 5; ++j)
            for (int i = 0; i < slots; ++i)
                p.quick[j][i] = p.at[names[holes[j].cube][i]];
    }
    return places;
}

bool possible(const Place& p, const string& v) {
    for (int q : p.test) if (v[q] == '0') return false;
    ++positive;
    for (int j = 0; j < 5; ++j) {
        const int* a = p.quick[j];
        unsigned bits = 0;
        for (int i = 0; i < slots; ++i) bits |= (v[a[i]] & 1u) << i;
        int k = key_of(bits);
        const auto& domain = table[k];
        assert(domain.parity == bits);
        Mask keep = required[j][k];
        for (int i = 0; i < slots && keep; ++i) {
            Mask small = domain.slot[i].small;
            keep &= v[a[i]] < '2' ? small : ~small;
        }
        if (!keep) return false;
    }
    return true;
}

using Counts = array<int, labels>;

// Keep all fillings with exactly these INTEGERS on every side.
bool fill(int c, const Counts& counts, State& state, const Changes& change) {
    unsigned bits = 0;
    for (int i = 0; i < slots; ++i) bits |= (counts[names[c][i]] & 1u) << i;
    unsigned restored = change.any() ? change.restored(bits) : bits;
    const auto& domain = table[key_of(restored)];
    assert(domain.parity == restored);
    if (change.any()) {
        change.filter(domain, bits, temporary[c]);
        active[c] = &temporary[c];
    } else {
        active[c] = &domain;
    }
    Mask options = active[c]->all;
    for (int i = 0; i < slots && options; ++i) {
        Mask small = active[c]->slot[i].small;
        options &= counts[names[c][i]] < 2 ? small : ~small;
    }
    state[c] = options;
    return options != 0;
}

void check(int pos, const Place& p, const string& v) {
    Counts counts;
    for (int q = 0; q < labels; ++q) {
        counts[q] = v[p.at[q]] - '0' - correction[q];
        if (counts[q] < 0 || counts[q] > 3) return;
    }
    if (five) ++positive;
    State base{};
    int special = cuts.front().cube;
    for (int c = 0; c < cubes; ++c)
        if (c != special && !fill(c, counts, base, missing[c])) return;
    // A contradiction even before filling the special cube rules out all eleven cuts.
    active[special] = nullptr;
    constexpr Mask all = (Mask(1) << cubes) - 1;
    if (!propagate<0,cubes,true>(base, Queue{all ^ (Mask(1)<<special)})) return;
    ++intact;
    for (int site = 0; site < int(cuts.size()); ++site) {
        auto [c, e, a, b] = cuts[site];
        auto change = missing[c];
        change.special = e;
        change.in = a;
        change.out = b;
        State state = base;
        // The preliminary propagation omitted messages to the special cube.
        for (auto& x : state.sent) x = 0;
        if (!fill(c, counts, state, change)) continue;
        if (!search(state, Queue{all})) continue;
        cout << "hit " << pos << " " << site << " " << v;
        for (int j = 0; j < cubes; ++j)
            cout << " " << active[j]->encoding[first(state[j])];
        cout << "\n";
        ++hits;
    }
}
} // namespace

int main(int argc, char **argv) {
    five = argc == 2 && string(argv[1]) == "--five";
    assert(argc == 1 || five);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    auto places = prepare();
    exclude_reference = false;
    string v;
    while (cin >> v) {
        ++fields;
        assert(int(v.size()) == n && v.find_first_not_of("0123") == string::npos);
        for (int i = 0; i < int(places.size()); ++i) {
            const Place& p = places[i];
            ++trials;
            if (!five && !possible(p, v)) continue;
            ++insertable;
            check(i,p,v);
        }
    }
    assert(cin.eof());
    cout << "summary " << fields << " " << trials << " " << positive << " "
         << insertable << " " << intact << " " << nodes << " " << hits << "\n";
}
