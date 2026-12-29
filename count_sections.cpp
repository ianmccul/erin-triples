// Restore arbitrary choices of starts at fixed, symmetric counts.
// Read projected selections from start_symmetry.cpp. See count-sections.md.
#include "parity_domains.hpp"
#include <algorithm>
#include <fstream>
#include <unordered_set>

using namespace std;

namespace {
struct Joint {
    int inside;
    int label[6]; // sources, then the three forbidden successors
};

// Set the domain on each of the original 70 cubes, not the smaller section.
int incidence[cubes][slots];
bool fills(const string& counts, State& state) {
    for (int c = 0; c < cubes; ++c) {
        unsigned parity = 0;
        int key = 0;
        for (int i = 0; i < slots; ++i) {
            unsigned x = counts[incidence[c][i]] - '0';
            parity |= (x & 1) << i;
            if (i < 21 && i % 3 < 2) key |= (x & 1) << (2*(i/3) + i%3);
        }
        const auto& d = table[key];
        assert(d.parity == parity);
        active[c] = &d;
        auto mask = d.all;
        for (int i = 0; i < slots; ++i) {
            auto selected = d.slot[i].small;
            if (counts[incidence[c][i]] >= '2') selected = ~selected;
            mask &= selected;
        }
        if (!mask) return false;
        state[c] = mask;
    }
    exclude_reference = false;
    return search(state, Queue{(Mask(1) << cubes) - 1});
}
} // namespace

int main(int argc, char **argv) {
    bool only = argc == 2 && string(argv[1]) == "--project";
    bool keep = only || (argc == 2 && string(argv[1]) == "--keep");
    assert(argc == 1 || keep);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_geometry();
    int n, m;
    cin >> n >> m;
    assert(cin && 0 < n && n <= 840 && 0 < m && m <= 840);
    vector<Joint> joints(m);
    for (auto& e : joints) {
        cin >> e.inside;
        for (int& i : e.label) {
            cin >> i;
            assert(cin && (only ? -1 : 0) <= i && i < 3*n);
        }
    }
    for (auto& row : incidence)
        for (auto& i : row) {
            cin >> i;
            assert(cin && 0 <= i && i < m);
        }
    for (int c = 0; c < cubes; ++c)
        for (int i = 0; i < slots; ++i) {
            auto j = links[c][i];
            assert(incidence[c][i] == incidence[j.cube][j.slot]);
        }

    unordered_set<string> seen;
    long long labelled = 0, samples = 0, success = 0;
    int weight;
    string word;
    while (cin >> weight) {
        cin >> word;
        assert(cin && int(word.size()) == n && weight >= 1);
        for (char x : word) assert('0' <= x && x <= '2');
        ++samples;
        labelled += weight;
        string z;
        z.reserve(m);
        for (const Joint& e : joints) {
            int image = 0;
            for (int j = 0; j < 6; ++j) {
                int u = e.label[j];
                if (u >= 0 && word[u / 3] == '0' + u % 3) image |= 1 << j;
            }
            int a = image & 7, b = image >> 3;
            auto k = popcount(unsigned(a));
            assert(k == popcount(unsigned(b)) && (!e.inside || k != 1 || a != b));
            z.push_back('0' + k);
        }
        if (!seen.insert(z).second) continue;
        if (keep) cout << "project " << z << "\n";
        if (only) continue;
        State state;
        if (fills(z, state)) {
            ++success;
            cout << "solution " << z << " " << word;
            for (int c = 0; c < cubes; ++c)
                cout << " " << active[c]->encoding[first(state[c])];
            cout << "\n";
        }
    }
    assert(cin.eof());
    cout << "summary " << samples << " " << labelled << " " << seen.size() << " "
         << success << " " << nodes << "\n";
}
