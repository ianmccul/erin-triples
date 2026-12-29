// Count ways to join the 186 common paths of the 5,002.
// Each of 20 Q-sets changes three exits. Nine exchanges change 14 each.
// The input gives the two possible successors of each path, in that order.
// C++20. See shared-passages.md and shared_passages.py.
#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
using namespace std;

namespace {
constexpr int size = 186;
using Permutation = array<unsigned char, size>;
Permutation exit_to[2], successor;
int counts[10][11]{};
bool eligible[512][1024]{};
unsigned mask;

void join(int pair, int doubles, int bits) {
    if (pair == 10) {
        int x = 0, n = 0;
        do {
            x = successor[x];
            ++n;
        } while (x);
        if (n == size) {
            ++counts[popcount(mask)][doubles];
            if (!doubles) {
                assert(!eligible[mask][bits]);
                eligible[mask][bits] = true;
            }
        }
        return;
    }
    // Plain at both exits of the same 192 leaves it a separate circuit.
    for (unsigned pick : {1u, 2u, 3u}) {
        int a = pair * 6;
        copy_n(&exit_to[pick & 1][a], 3, &successor[a]);
        copy_n(&exit_to[pick >> 1][a+3], 3, &successor[a+3]);
        join(pair+1, doubles+(pick==3), bits+((pick==2)<<pair));
    }
}

void count_pairs() {
    int pairs[5]{};
    for (mask=0; mask<512; ++mask) {
        int n = popcount(mask);
        if (n>4) continue; // once per unordered pair, cheaper member first
        for (int q=0; q<1024; ++q)
            pairs[n] += eligible[mask][q] && eligible[511-mask][1023-q];
    }
    for (int i=0; i<5; ++i)
        cout << "pair " << 393+6*i << ' ' << 447-6*i << ' ' << pairs[i] << '\n';
}
} // namespace

int main() {
    for (auto& image : exit_to) {
        bool seen[186]{};
        for (auto& entry : image) {
            int x;
            cin >> x;
            assert(cin && 0<=x && x<186 && !seen[x]);
            seen[x] = true;
            entry = static_cast<unsigned char>(x);
        }
    }
    // Mixing whole switches always gives another permutation.
    for (int i=0; i<186;) {
        int end = i+(i<60 ? 3 : 14);
        for (int j=i; j<end; ++j) {
            assert(exit_to[0][j] != exit_to[1][j]);
            assert(find(exit_to[0].begin()+i,exit_to[0].begin()+end,exit_to[1][j]) !=
                   exit_to[0].begin()+end);
        }
        i=end;
    }
    for (mask=0; mask<512; ++mask) {
        for (int i=0; i<9; ++i)
            copy_n(&exit_to[mask>>i & 1][60+14*i],14,&successor[60+14*i]);
        join(0,0,0);
    }
    for (int i=0; i<10; ++i) {
        cout << "count " << i;
        for (int v : counts[i]) cout << ' ' << v;
        cout << '\n';
    }
    count_pairs();
}
