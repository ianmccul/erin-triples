#pragma once
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

namespace {
using std::cin;
using std::vector;
constexpr int every_bit = 4095;

// Global consistency test. Each start indicator occurs at a suffix and
// in two joints. A local partial assignment has two six-bit masks, the
// first for indicators forced present, the second for indicators absent.
struct JointSlot { int list, position; };
int triple[840], joint[840][6];
JointSlot other[2520][2];
std::uint16_t closure[4][4096], sizes[4][4096];
vector<int> choices[4];
// 0 allows all joint states, 1 excludes a singleton plain, 2 is a
// suffix and 3 requires a singleton plain.
int type[1680];

void read_joints() {
    for (int i = 0, x; i < 17; ++i) {
        cin >> x;
        choices[0].push_back(x);
        if (x != 9 && x != 18 && x != 36) choices[1].push_back(x);
        else choices[3].push_back(x);
    }
    choices[2] = {1, 2, 4};
    for (int k = 0; k < 4; ++k) for (int m = 0; m <= every_bit; ++m) {
        int forced = every_bit;
        for (int w : choices[k]) {
            int full = w + 64*((k == 2 ? 7 : 63) ^ w);
            if ((full & m) == m) {
                forced &= full;
                sizes[k][m] |= 1 << std::popcount(unsigned(w & 7));
            }
        }
        closure[k][m] = forced;  // all means that no choice remains
    }
    int seen[2520][2]{};
    for (int j = 0; j < 840; ++j) {
        cin >> triple[j];
        type[840+j] = 2;
        for (int i = 0; i < 6; ++i) {
            int u;
            cin >> u;
            joint[j][i] = u;
            ++seen[u][i/3];
            other[u][i/3] = {j, i};
        }
    }
    for (auto& v : seen) assert(v[0] == 1 && v[1] == 1);
    assert(cin);
}

struct JointState {
    std::uint16_t fixed[1680]{};
    bool pending[1680]{};
    int todo[1680]{}, count = 0;

    void add(int j, int pos) {
        if (fixed[j] >> pos & 1) return;
        fixed[j] |= 1 << pos;
        if (!pending[j]) {
            pending[j] = true;
            todo[count++] = j;
        }
    }

    void choose(int suffix, int a) {
        add(840+suffix, a);
        for (auto [j, i] : other[3*suffix+a]) add(j, i);
    }

    void exclude(int suffix, int a) {
        add(840+suffix, a+6);
        for (auto [j, i] : other[3*suffix+a]) add(j, i+6);
    }

    bool propagate() {
        while (count) {
            int j = todo[--count];
            pending[j] = false;
            int updated = closure[type[j]][fixed[j]];
            if (updated == every_bit) return false;
            unsigned extra = fixed[j] ^ updated;
            fixed[j] = updated;
            for (; extra; extra &= extra-1) {
                int h = std::countr_zero(extra), i = h % 6, offset = h-i;
                if (j >= 840) {
                    for (auto [k, a] : other[3*(j-840)+i]) add(k, offset+a);
                } else {
                    int u = joint[j][i];
                    add(840+u/3, offset+u%3);
                    auto [k, a] = other[u][i < 3];
                    add(k, offset+a);
                }
            }
        }
        return true;
    }

    // Install each known suffix once, before the first propagation.
    // All three bits are copied to both incident joints.
    void preset(int suffix, int a) {
        assert(!fixed[840+suffix]);
        int val = 1 << a;
        fixed[840+suffix] = val + 64*(7 ^ val);
        for (int j = 0; j < 3; ++j)
            for (auto [k, i] : other[3*suffix+j]) {
                fixed[k] |= (j == a ? 1 : 64) << i;
                if (!pending[k]) {
                    pending[k] = true;
                    todo[count++] = k;
                }
            }
    }
};
} // namespace
