// Apply a set of parity differences to the labelled tables at 5,040.
// C++20, keep assertions enabled. See parity-radius.md.
#include "parity_domains.hpp"
#include <algorithm>
#include <cstring>
#include <fstream>
#include <sstream>

namespace {
using namespace std;
using Key = array<uint16_t, cubes>;
struct Centre {
    Key field;
    bool known;
    array<array<int, 12>, cubes> counts;
};
int index_at[cubes][slots];
struct Perturbation {
    Key field{};
    int weight;
};
int compact(unsigned p) {
    unsigned key = 0;
    for (int i = 0; i < 7; ++i)
        key |= ((p >> (3 * i)) & 3) << (2 * i);
    return key;
}
template <class F> Key pack(F value, bool delta) {
    Key k;
    for (int c = 0; c < cubes; ++c) {
        unsigned p = 0;
        for (int i = 0; i < slots; ++i)
            p |= unsigned(value(index_at[c][i])) << i;
        k[c] = compact(p);
        if (!delta)
            assert(table[k[c]].parity == p);
        else
            assert((table[k[c] ^ 16383].parity ^ 0xffffffu) == p);
    }
    return k;
}
void load(vector<Centre> &centres) {
    read_geometry();
    int freq[840]{};
    for (auto &row : index_at)
        for (int &x : row) {
            cin >> x;
            assert(cin && 0 <= x && x < 840);
            ++freq[x];
        }
    for (int x : freq)
        assert(x == 2);
    for (int c = 0; c < cubes; ++c)
        for (int j = 0; j < slots; ++j) {
            const auto &e = links[c][j];
            assert(index_at[c][j] == index_at[e.cube][e.slot]);
        }
    int count;
    cin >> count;
    assert(count == 15304 || count == 210);
    centres.resize(count);
    for (int k = 0; k < count; ++k) {
        string b, t;
        cin >> b >> t;
        auto &r = centres[k];
        r.known = t != "-";
        assert(r.known == (count==15304 && k > 0 && k <= 8301));
        assert(cin && b.size() == 840 && b.find_first_not_of("01") == b.npos);
        r.field = pack([&](int j) { return b[j] - '0'; }, false);
        if (r.known) {
            assert(t.size() == 840 && t.find_first_not_of("0123") == t.npos);
            for (int j = 0; j < 840; ++j)
                assert(((b[j] - '0') ^ (t[j] - '0')) % 2 == 0);
            for (int c = 0; c < cubes; ++c)
                for (int j = 0; j < 12; ++j)
                    r.counts[c][j] = t[index_at[c][j]] - '0';
        }
    }
    string extra;
    assert(!(cin >> extra));
}
void deltas(const char *file, vector<Perturbation> &out, int from, int to) {
    ifstream in(file);
    string line;
    bool done = false;
    while (getline(in, line)) {
        istringstream s(line);
        string tag;
        s >> tag;
        if (tag == "supports" || tag == "weight")
            continue;
        if (tag == "complete") {
            int radius, a, b;
            s >> radius >> a >> b;
            assert(!done && s && radius >= to && a == 1 && b == radius / 4);
            done = true;
            continue;
        }
        assert(!done && tag == "orbit");
        int w, size;
        s >> w >> size;
        assert(s && w > 0 && size > 0 && 5040 % size == 0);
        if (w < from || w > to)
            continue;
        unsigned x[35]{};
        int a, sum = 0;
        while (s >> a) {
            assert(0 <= a && a < 35 && x[a] == 0);
            s >> x[a];
            assert(s && x[a] > 0 && x[a] < (1u << 24));
            sum += popcount(x[a]);
        }
        assert(sum == w);
        out.push_back({pack([&](int j) { return (x[j / 24] >> (j % 24)) & 1u; }, true), w});
    }
    assert(done && (!out.empty() || to == 0));
}
bool test(const Key &v, const Key &d, bool exclude, State &z) {
    for (int c = 0; c < cubes; ++c) {
        active[c] = &table[v[c] ^ d[c]];
        z[c] = active[c]->all;
    }
    exclude_reference = exclude;
    return search(z, Queue{(Mask(1) << cubes) - 1});
}
void exclude_this(const Key &v, const Key &d, const State &z) {
    for (int c = 0; c < cubes; ++c)
        for (int a = 0; a < 12; ++a) {
            auto &b = *active[c];
            bool small = z.remaining[c] & b.slot[a].small;
            assert(!small || !(z.remaining[c] & ~b.slot[a].small));
            reference[c][a] = int((b.parity >> a) & 1) + 2 * (!small);
        }
    State other;
    if (test(v, d, true, other)) {
        cerr << "More than one count vector at a positive distance" << endl;
        abort();
    }
}
void witness(int i, int j, int weight, const State &z) {
    cout << "witness " << i << ' ' << j << ' ' << weight;
    for (int c = 0; c < cubes; ++c)
        cout << ' ' << active[c]->encoding[first(z.remaining[c])];
    cout << endl;
}
} // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 6);
    int start = stoi(argv[2]), end = stoi(argv[3]), from = stoi(argv[4]), to = stoi(argv[5]);
    vector<Centre> centres;
    load(centres);
    assert(start >= 0 && start < end && end <= int(centres.size()) && 0 <= from && from <= to);
    vector<Perturbation> v;
    deltas(argv[1], v, from, to);
    cout << "start " << start << ' ' << end << ' ' << from << ' ' << to << ' ' << v.size() << endl;
    for (int i = start; i < end; ++i) {
        auto &r = centres[i];
        nodes = leaves = 0;
        int hits = 0;
        if (from == 0) {
            State z;
            reference = r.counts;
            if (test(r.field, Key{}, r.known, z)) {
                witness(i, -1, 0, z);
                ++hits;
            }
        }
        for (int j = 0; j < int(v.size()); ++j) {
            State z;
            if (test(r.field, v[j].field, false, z)) {
                witness(i, j, v[j].weight, z);
                ++hits;
                exclude_this(r.field, v[j].field, z);
            }
        }
        cout << "checked " << i << ' ' << (v.size() + (from == 0)) << ' ' << hits << ' ' << nodes
             << ' ' << leaves << '\n';
        if (i % 32 == 31)
            cout.flush();
    }
    cout << "finished " << start << ' ' << end << endl;
}
