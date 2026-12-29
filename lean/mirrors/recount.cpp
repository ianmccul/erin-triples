// Independent reading of the questions proposed by guide.cpp.
// Each variable occurs in at most two joints and one suffix triple.
// Keep the partial assignment on each of these as a base-three number.
// All 3^6 = 729 possible partial assignments can be checked up front.
#ifdef NDEBUG
#error "Compile with assertions enabled"
#endif
#include <array>
#include <cassert>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <iostream>
using namespace std;

constexpr int countVars = 1296, countLists = 864;
constexpr int pow3[7] = {1,3,9,27,81,243,729};
constexpr int no = 1 << 14;
struct Link { int list, weight; };
array<Link,3> usingVar[countVars];
int members[countLists][6];
uint16_t deduce[countLists][729]; // low six bits true, next six false

int weight[countVars];
long long emptyAxis = 0, fullAxis = 0;

void prepare() {
    for (int &v : weight) { cin >> v; assert(cin && -1<=v && v<=1); }
    int degree[countVars]{};
    for (int j = 0; j < countLists; ++j) {
        int size = 3;
        uint64_t mask = 22; // only 001, 010 and 100
        if (j < 432) cin >> size >> mask;
        assert(cin && size > 0 && size <= 6);
        for (int k = 0; k < size; ++k) {
            int v = 3 * (j-432) + k;
            if (j < 432) cin >> v;
            assert(cin && 0 <= v && v < countVars && degree[v] < 3);
            usingVar[v][degree[v]++] = {j,pow3[k]};
            members[j][k] = v;
        }
        for (int s = 0; s < pow3[size]; ++s) {
            int yes = 0, off = 0;
            for (int k = 0; k < size; ++k) {
                int t = s / pow3[k] % 3;
                if (t == 1) yes |= 1 << k;
                if (t == 2) off |= 1 << k;
            }
            int all = (1<<size)-1, possible = 0, required = all;
            for (int w = 0; w <= all; ++w)
                if ((mask >> w & 1) && (w & yes) == yes && !(w & off)) {
                    possible |= w;
                    required &= w;
                }
            deduce[j][s] = required & ~possible ? no :
                (required & ~yes) | ((all & ~possible & ~off) << 6);
        }
    }
    for (int n : degree) assert(n >= 1 && n <= 3);
}

struct State {
    uint8_t picked[countVars]{};
    uint16_t local[countLists]{};
    bool set(int v, int val) {
        int queue[countVars], n = 0;
        auto take = [&](int i, int t) {
            if (picked[i]) return picked[i] == t;
            picked[i] = t;
            queue[n++] = i;
            return true;
        };
        if (!take(v,val)) return false;
        for (int i = 0; i < n; ++i) {
            int a = queue[i];
            for (auto [j,m] : usingVar[a]) {
                if (!m) continue;
                local[j] += m*picked[a];
                unsigned todo = deduce[j][local[j]];
                if (todo == no) return false;
                while (todo) {
                    int k = countr_zero(todo);
                    if (!take(members[j][k%6],1+k/6)) return false;
                    todo &= todo-1;
                }
            }
        }
        return true;
    }
    void count() const {
        int used = 0, signedCount = 0;
        for (int i = 0; i < countVars; i += 3) {
            int choice = -1;
            for (int k = 0; k < 3; ++k) {
                if (picked[i+k] == 1) {
                    assert(choice == -1);
                    choice = k;
                } else assert(picked[i+k] == 2);
            }
            assert(choice != -1);
            int m = weight[i+choice];
            used += (m != 0);
            signedCount += m;
        }
        assert(used == signedCount);
        if (used == 0) ++emptyAxis;
        else { assert(used == 24); ++fullAxis; }
    }
};

void visit(State s, FILE *f) {
    while (true) {
        int a = getc(f), b = getc(f);
        assert(1 <= a && a <= 126 && 1 <= b && b <= 126);
        int step = a-1 + 126*(b-1);
        if (step < countVars) {
            State trial = s;
            bool works = trial.set(step,1);
            assert(!works);
            if (!s.set(step,2)) return;
        } else if (1728 <= step && step < 2160) {
            for (int k = 0; k < 3; ++k) {
                State t = s;
                if (t.set(3*(step-1728)+k,1)) visit(t,f);
            }
            return;
        } else {
            assert(step == 2160);
            s.count();
            return;
        }
    }
}

int main(int argc, char **argv) {
    assert(argc == 2);
    prepare();
    State start;
    bool live = true;
    int x;
    while (cin >> x) {
        assert(0 <= x && x < countVars);
        if (live) live = start.set(x,1);
    }
    assert(cin.eof());
    FILE *f = fopen(argv[1],"rb");
    assert(f);
    if (live) visit(start,f);
    int extra = getc(f);
    assert(extra == EOF && feof(f) && !ferror(f));
    fclose(f);
    cout << emptyAxis << " " << fullAxis << "\n";
}
