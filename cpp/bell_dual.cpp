// Count the supports of characters on the 80 crossing corners.
// See bell-gap.md. Input consists of 240 unsigned integers.
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>

#ifdef NDEBUG
#error Keep assertions enabled
#endif

struct Bits {
    std::uint64_t a[4]{};
    void add(const Bits &b) {
        for (int i = 0; i < 4; i++)
            a[i] ^= b.a[i];
    }
    int weight() const {
        return std::popcount(a[0] | a[1]) + std::popcount(a[2] | a[3]);
    }
};

int main() {
    Bits v[29];
    for (int j = 0; j < 80; j++) {
        unsigned x, y, z;
        std::cin >> x >> y >> z;
        assert(std::cin && (x ^ y) == z && (x | y) < (1u << 29));
        for (int i = 0; i < 29; i++) {
            if ((x >> i) & 1) v[i].a[2*(j/64)] |= std::uint64_t(1) << (j%64);
            if ((y >> i) & 1) v[i].a[2*(j/64)+1] |= std::uint64_t(1) << (j%64);
        }
    }
    // Consecutive binary reflected Gray words differ in this one bit.
    Bits val;
    int tally[81] = {1};
    for (unsigned j = 1; j < (1u << 29); j++) {
        val.add(v[std::countr_zero(j)]);
        tally[val.weight()]++;
    }
    for (int i = 0; i <= 80; i++)
        if (tally[i])
            std::cout << i << " " << tally[i] << "\n";
}
