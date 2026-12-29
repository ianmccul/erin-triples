#pragma once
// Front-cube changes shared by the near-extent checks.
#include "parity_domains.hpp"

namespace {
int names[cubes][slots];
struct Changes {
    unsigned omitted = 0;
    int special = -1, in = -1, out = -1;
    bool any() const { return omitted || special >= 0; }

    // Restore dummy edges in colour 0 and use the same colour at
    // both ends of the short edge to find the ordinary cube domain.
    unsigned restored(unsigned parity) const {
        int edge = 0;
        for (int e = 0; e < 4; ++e) {
            for (int d = 0; d < 4; ++d) {
                if (e == d) continue;
                if (omitted >> edge & 1) {
                    parity ^= 1u << (3*e);
                    parity ^= 1u << (12+3*d);
                }
                if (edge == special) {
                    parity ^= 1u << (3*e+in);
                    parity ^= 1u << (3*e+out);
                }
                ++edge;
            }
        }
        return parity;
    }

    // Check and undo the restorations. The stored colours use the
    // incoming end at the short edge. Missing edges are always zero.
    void filter(const Domain& ordinary, unsigned wanted, Domain& result) const {
        result = {};
        for (int code : ordinary.encoding) {
            int pattern[slots]{}, z = code, edge = 0;
            bool ok = true;
            for (int e = 0; e < 4; ++e) {
                for (int d = 0; d < 4; ++d) {
                    if (d == e) continue;
                    int a = z % 3, b = a;
                    z /= 3;
                    if (omitted >> edge & 1) {
                        ok &= a == 0;
                    } else {
                        if (edge == special) {
                            ok &= a == in;
                            b = out;
                        }
                        pattern[3*e+b] |= 1 << (d - (d > e));
                        pattern[12+3*d+a] |= 1 << (e - (e > d));
                    }
                    ++edge;
                }
            }
            if (!ok) continue;
            unsigned actual = 0;
            for (int i = 0; i < slots; ++i)
                actual |= unsigned(std::popcount(unsigned(pattern[i])) & 1) << i;
            assert(actual == wanted);
            add_choice(result, code, pattern, wanted);
        }
    }
};

} // namespace
