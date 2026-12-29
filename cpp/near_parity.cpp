// Joint parities for a true block of 5,002. See near-parity.md.
// Input is prepared by near_parity.py.
#include "near_domains.hpp"

namespace {
const Domain& full(unsigned parity) {
    unsigned k = 0;
    for (int i = 0; i < 7; ++i) k |= ((parity >> (3*i)) & 3u) << (2*i);
    const Domain& d = table[k];
    assert(d.parity == parity);
    return d;
}

void batch(int key, int fields) {
    std::array<Changes, cubes> change;
    std::array<Domain, cubes> modified;
    for (int i = 0; i < 6; ++i) {
        int c, j;
        std::cin >> c >> j;
        assert(0 <= c && c < cubes && 0 <= j && j < 12);
        assert(!(change[c].omitted >> j & 1));
        change[c].omitted |= 1u << j;
    }
    int c, j, a, b;
    std::cin >> c >> j >> a >> b;
    assert(0 <= c && c < cubes && 0 <= j && j < 12);
    assert(0 <= a && a < 3 && 0 <= b && b < 3 && a != b && !(change[c].omitted >> j & 1));
    change[c].special = j;
    change[c].in = a;
    change[c].out = b;
    nodes = leaves = 0;
    int excluded = 0, found = 0;
    for (int id = 0; id < fields; ++id) {
        std::string line;
        int skip;
        std::cin >> skip >> line;
        assert(std::cin && (skip == 0 || skip == 1) && line.size() == 840);
        assert(line.find_first_not_of("01") == std::string::npos);
        excluded += skip;
        State state;
        bool ok = true;
        for (int k = 0; k < cubes; ++k) {
            unsigned parity = 0;
            for (int i = 0; i < slots; ++i)
                parity |= unsigned(line[839-names[k][i]]-'0') << i;
            if (change[k].any()) {
                const Domain& source = full(change[k].restored(parity));
                change[k].filter(source, parity, modified[k]);
                active[k] = &modified[k];
            } else {
                active[k] = &full(parity);
            }
            state[k] = active[k]->all;
            if (!state[k]) ok = false;
        }
        if (!ok) continue;
        exclude_reference = skip;
        if (search(state, Queue{(Mask(1) << cubes)-1})) {
            ++found;
            std::cout << "witness " << key << " " << id;
            for (int k = 0; k < cubes; ++k)
                std::cout << " " << active[k]->encoding[first(state[k])];
            std::cout << "\n";
        }
    }
    std::cout << "complete " << key << " " << fields << " " << nodes << " "
              << leaves << " " << excluded << " " << found << std::endl;
}
} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    read_geometry();
    std::string known;
    std::cin >> known;
    assert(known.size() == 840 && known.find_first_not_of("0123") == std::string::npos);
    int freq[840]{};
    for (int c = 0; c < cubes; ++c) {
        for (int i = 0; i < slots; ++i) {
            int q;
            std::cin >> q;
            assert(std::cin && 0 <= q && q < 840);
            names[c][i] = q;
            ++freq[q];
            if (i < 12) reference[c][i] = known[q]-'0';
        }
    }
    for (int n : freq) assert(n == 2);
    for (int c = 0; c < cubes; ++c)
        for (int i = 0; i < slots; ++i) {
            auto& e = links[c][i];
            assert(names[c][i] == names[e.cube][e.slot]);
        }
    int key, fields;
    while (std::cin >> key && key >= 0) {
        std::cin >> fields;
        assert(std::cin && fields > 0);
        batch(key, fields);
    }
    assert(std::cin && key == -1);
}
