// Use with count_5002.py. In each adjacent pair of Q-sets the
// permitted combinations are BP, PB, BB. Each bobbed Q-set costs 3.
#include <bit>
#include <cassert>
#include <iostream>
#include <string>
#include "calling_graph.hpp"

namespace {
int next_source[2][60], successor[60], counts[835];

bool links;
int qcounts[835][21], base;

void visit(int pair, int bobs, int code) {
    if (pair == 10) {
        int length = 0, position = 0;
        do {
            position = successor[position];
            ++length;
        } while (position);
        if (length == 60) {
            ++counts[bobs];
            assert((bobs-base)%3==0);
            ++qcounts[bobs][(bobs-base)/3];
            if (links) calling_graph::add(code, bobs);
        }
        return;
    }
    for (unsigned choice = 1; choice < 4; ++choice) {
        for (int i = 0; i < 6; ++i) {
            int j = 6*pair + i;
            successor[j] = next_source[(choice >> (i/3)) & 1][j];
        }
        visit(pair + 1, bobs + 3*std::popcount(choice),
              code + (choice-1)*calling_graph::radix[pair]);
    }
}
} // namespace

int main(int argc, char **argv) {
    bool by_q = argc == 2 && std::string(argv[1]) == "--qsets";
    assert(argc == 1 || by_q || (argc == 4 && std::string(argv[1]) == "--links"));
    links = (argc == 4);
    if (links) calling_graph::begin();
    for (unsigned mask = 0; mask < 512; ++mask) {
        unsigned label, fixed;
        std::cin >> label >> fixed;
        for (auto& row : next_source) {
            bool seen[60]{};
            for (int& i : row) {
                std::cin >> i;
                assert(std::cin && i >= 0 && i < 60 && !seen[i]);
                seen[i] = true;
            }
        }
        for (int j = 0; j < 60; j += 3) {
            for (int k = j; k < j + 3; ++k) {
                int image = next_source[1][k];
                assert(image == next_source[0][j] || image == next_source[0][j+1]
                       || image == next_source[0][j+2]);
            }
        }
        assert(label == mask && fixed <= 1);
        base = 363 + 6*std::popcount(mask);
        if (!fixed) visit(0, base, mask*calling_graph::width);
    }
    if (by_q) {
        for (int b=0; b<=834; b++) for (int q=0; q<=20; q++)
            if (qcounts[b][q]) std::cout<<b<<' '<<q<<' '<<qcounts[b][q]<<'\n';
        return 0;
    }
    if (links) calling_graph::report(std::stoi(argv[2]), std::stoi(argv[3]));
    for (int b = 0; b <= 834; ++b)
        if (counts[b]) std::cout << b << ' ' << counts[b] << '\n';
}
