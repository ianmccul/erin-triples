// Count the cycles after the fixed paths have been shortened.
// In both searches 20 switches remain. The paths carry their true lengths.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
#include <utility>

namespace {
using std::array;
using std::cin;
using std::cout;
using Integer = std::int64_t;

struct Edge {
    int target, length, bobs;
};

struct Tally {
    Integer count = 0;
    int first = -1, second = -1, best = -1, short_bobs = -1;

    void add(int a, int b, int copies, int value, int small) {
        if (count == 0 || value < best) {
            first = a;
            second = b;
            best = value;
            short_bobs = small;
        }
        count += copies;
    }

    void print(const char* word, int key) const {
        if (count != 0)
            cout << word << " " << key << " " << count << " " << first << " "
                 << second << " " << best << " " << short_bobs << "\n";
    }
};

array<Tally,421> lengths;
array<Tally,841> bobs;
array<Integer,61> histogram{};
array<int,61> longest{};

// Each cut belongs to the same cycle as the first Q-source reached
// from its destination. Some pairs of cuts require particular Q calls.
struct Cut {
    int i, j, mask, value;
};

array<array<array<Integer,841>,4>,3> joins{};

using Options = array<std::vector<Cut>,3>;

// Count openings obtained by crossing two destinations at a joint.
// A full joint gives two inverse constructions of the same open
// word. Charge it only to the cover taking three plains there.
array<std::vector<std::pair<int,int>>,2> doubles;
array<array<Integer,2>,841> opened{};
array<array<Integer,841>,3> chances{};
Integer openings[3][4]{};

// At fixed starts count words separately for each row that could be
// renamed to rounds. A double has one possible gap if its calls agree.
// At a plain triple each unordered pair gives a different gap.
array<int,200> by_start{};
std::map<int,int> multiplicity;

void open_words(std::uint64_t cycle, int pattern, int copies, int maximum, int calls) {
    int d[2]{}, q[2]{}, gap = 0;
    for (int c : {0,1}) {
        for (auto [i, j] : doubles[c]) {
            int split = ((cycle >> i) ^ (cycle >> j)) & 1;
            d[c] += split;
            by_start[gap++] += split;
        }
    }
    for (int i = 0; i < 20; ++i) {
        int hits = (cycle >> (3*i)) & 7;
        if (hits == 0 || hits == 7) continue;
        int bob = (pattern >> i) & 1;
        q[bob] += 2;
        if (!bob) {
            for (int j = 0; j < 3; ++j)
                by_start[gap+3*i+j] += ((hits >> j) ^ (hits >> ((j+1)%3))) & 1;
        }
    }
    assert(q[0] + q[1] > 0);
    assert(2 <= calls && calls < 840);
    opened[calls+1][0] += copies*d[0];
    opened[calls-2][0] += copies*d[1];
    opened[calls+1][1] += copies*q[0];
    for (int group = 0; group < 3; ++group) {
        if ((group == 1 && maximum != 420) || (group == 2 && maximum != 810)) continue;
        chances[group][d[0]+d[1]+q[0]+q[1]] += copies;
        for (int i : {0,1}) {
            openings[group][i] += copies*d[i];
            openings[group][2+i] += copies*q[i];
        }
    }
}

void splices(const Options& options, std::uint64_t cycle, int pattern,
             int maximum, int copies) {
    int all = 0;
    for (int kind = 0; kind < 4; ++kind) {
        int count = 0;
        if (kind < 3) {
            for (auto [i,j,mask,value] : options[kind])
                count += ((pattern & mask) == value) &
                         (((cycle >> i) ^ (cycle >> j)) & 1);
            all += count;
        } else {
            count = all;
        }
        assert(count <= 840);
        joins[0][kind][count] += copies;
        if (maximum == 420) joins[1][kind][count] += copies;
        if (maximum == 810) joins[2][kind][count] += copies;
    }
}

template<int N>
void read(Edge (&table)[2][N]) {
    for (auto& row : table) {
        std::array<bool,N> used{};
        int sum = 0;
        for (auto& e : row) {
            cin >> e.target >> e.length >> e.bobs;
            assert(cin && 0 <= e.target && e.target < N && !used[e.target]);
            assert(e.length > 0 && e.bobs >= 0 && e.bobs <= e.length);
            used[e.target] = true;
            sum += e.length;
        }
        assert(sum == 840);
    }
    for (int i = 0; i < N; i += N/20) {
        int sum[2]{};
        for (int j = i; j < i+N/20; ++j) {
            for (int k = 0; k < 2; ++k) sum[k] += table[k][j].length;
            bool found = false;
            for (int t = i; t < i+N/20; ++t)
                found |= table[0][j].target == table[1][t].target;
            assert(found);
        }
        assert(sum[0] == sum[1]);
    }
}

void six(int mask, int copies) {
    Edge table[2][60];
    read(table);
    Options options;
    for (auto& cuts : options) {
        int n;
        cin >> n;
        assert(cin && 0 <= n && n <= 840);
        cuts.resize(n);
        for (auto& [i,j,m,v] : cuts) {
            cin >> i >> j >> m >> v;
            assert(cin && 0 <= i && i < 60 && 0 <= j && j < 60);
            assert(0 <= m && m < (1 << 20) && (m & v) == v);
        }
    }
    for (auto& cuts : doubles) {
        int n;
        cin >> n;
        assert(cin && 0 <= n && n <= 420);
        cuts.resize(n);
        for (auto& [i,j] : cuts) {
            cin >> i >> j;
            assert(cin && 0 <= i && i < 60 && 0 <= j && j < 60);
        }
        // Two ends on the same forced path always belong to one block.
        std::erase_if(cuts, [](auto p) { return p.first == p.second; });
    }
    assert(doubles[0].size() + doubles[1].size() + 60 == by_start.size());
    by_start.fill(0);
    int minimum = 60, top = 0, pairs = 0;
    for (int pattern = 0; pattern < (1 << 20); ++pattern) {
        std::uint64_t unseen = (1ULL << 60) - 1;
        std::uint64_t second = 0;
        int blocks = 0, maximum = 0, short_bobs = 0, calls = 0;
        do {
            int start = std::countr_zero(unseen), i = start, distance = 0, cost = 0;
            do {
                unseen ^= 1ULL << i;
                Edge p = table[(pattern >> (i/3)) & 1][i];
                distance += p.length;
                cost += p.bobs;
                i = p.target;
            } while (i != start);
            if (distance > maximum) {
                short_bobs = calls;
                maximum = distance;
            } else {
                short_bobs = cost;
            }
            calls += cost;
            if (++blocks == 1) second = unseen;
        } while (unseen);
        assert(blocks % 2 == 0 && calls % 3 == 0);
        histogram[blocks] += copies;
        longest[blocks] = std::max(longest[blocks], maximum);
        top = std::max(top, maximum);
        minimum = std::min(minimum, blocks);
        if (blocks == 2) {
            ++pairs;
            splices(options, second, pattern, maximum, copies);
            open_words(second, pattern, copies, maximum, calls);
            if (maximum == 420)
                cout << "half " << mask << " " << pattern << " " << copies << "\n";
            lengths[840-maximum].add(mask, pattern, copies, calls, short_bobs);
            bobs[calls].add(mask, pattern, copies, 840-maximum, short_bobs);
        }
    }
    for (int n : by_start) multiplicity[n] += copies;
    cout << "case " << mask << " " << copies << " " << minimum << " "
         << top << " " << pairs << "\n";
}

void twenty_one() {
    Edge table[2][200];
    read(table);
    array<int,200> visited{};
    int minimum = 200, maximum = 0, best = 0, count = 0;
    for (int pattern = 0; pattern < (1 << 20); ++pattern) {
        int blocks = 0, top = 0;
        for (int start = 0; start < 200; ++start) {
            if (visited[start] == pattern + 1) continue;
            int i = start, distance = 0;
            do {
                visited[i] = pattern + 1;
                Edge p = table[(pattern >> (i/10)) & 1][i];
                distance += p.length;
                i = p.target;
            } while (i != start);
            ++blocks;
            top = std::max(top, distance);
        }
        minimum = std::min(minimum, blocks);
        if (top > maximum) {
            maximum = top;
            count = 0;
            best = pattern;
        }
        count += top == maximum;
    }
    cout << "kind21 " << minimum << " " << maximum << " " << count << " " << best << "\n";
}
} // namespace

int main() {
    int cases = 0, total = 0;
    cin >> cases;
    for (int i = 0; i < cases; ++i) {
        int mask, copies;
        cin >> mask >> copies;
        assert(cin && copies >= 1 && 20 % copies == 0);
        six(mask, copies);
        total += copies;
    }
    assert(total == 1024);
    for (auto [n, count] : multiplicity)
        cout << "same " << n << " " << count << "\n";
    for (int i = 0; i <= 60; ++i) if (histogram[i])
        cout << "blocks " << i << " " << histogram[i] << " " << longest[i] << "\n";
    for (int i = 0; i <= 420; ++i) lengths[i].print("length", i);
    for (int i = 0; i <= 840; ++i) bobs[i].print("bobs", i);
    twenty_one();
    for (int n = 0; n <= 840; ++n) if (opened[n][0] || opened[n][1])
        cout << "open " << n << " " << opened[n][0] << " " << opened[n][1] << "\n";
    for (int g = 0; g < 3; ++g) {
        cout << "cuts " << g;
        for (auto v : openings[g]) cout << " " << v;
        cout << "\n";
        for (int n = 0; n <= 840; ++n) if (chances[g][n])
            cout << "chance " << g << " " << n << " " << chances[g][n] << "\n";
    }
    for (int family = 0; family < 3; ++family)
        for (int kind = 0; kind < 4; ++kind)
            for (int n = 0; n <= 840; ++n) if (joins[family][kind][n])
                cout << "joins " << family << " " << kind << " " << n << " "
                     << joins[family][kind][n] << "\n";
}
