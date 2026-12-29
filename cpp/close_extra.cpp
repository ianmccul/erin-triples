// Test additional affine systems for close matches at 5,002.
// The prefix of a basis fixes all the cubes used in a preliminary
// test. A limit there is a pass. The last test has no node limit.
#define ERIN_PAIRED
#define ERIN_UNION
#include "near_actions.cpp"

namespace {
struct Stage {
    int bits = 0;
    Mask used = 0;
    array<unsigned, cubes> open{};
    vector<int> places;
    Word runs = 0, kept = 0;
    bool succeeds(const Field &v) {
        ++runs;
        State st{};
        active.fill(nullptr);
        internal = open;
        for (int c : places) {
            auto k = v[c];
            if (!base[c].any())
                active[c] = &table[k];
            else {
                auto &cached = masks[c][k];
                if (!cached) {
                    cached = make_unique<Domain>();
                    restore(base[c], k, *cached);
                }
                active[c] = cached.get();
                if (!active[c]->all)
                    return false;
            }
            st[c] = active[c]->all;
        }
        partial_limit = nodes + 300;
        if (!search<0, cubes, true>(st, Queue{used}))
            return false;
        ++kept;
        return true;
    }
};
vector<Stage> stages;
vector<Field> add;
int job, dim;
Word exact_runs;
void test(const Field &v, Word num, int i) {
    auto &s = stages[i];
    int b = s.bits;
    if (b == dim) {
        ++exact_runs;
        trial(job, num, v);
        return;
    }
    if (!s.succeeds(v))
        return;
    int n = stages[i + 1].bits - b;
    Field y = v;
    for (Word x = 0; x < (Word(1) << n); ++x) {
        if (x) {
            const auto &w = add[b + countr_zero(x)];
            for (int j = 0; j < cubes; ++j)
                y[j] ^= w[j];
        }
        test(y, num ^ ((x ^ (x >> 1)) << b), i + 1);
    }
}

void prepare() {
    for (auto &s : stages) {
        if (s.bits == dim)
            continue;
        for (int c = 0; c < cubes; ++c) {
            if (c == special)
                continue;
            bool fixed = true;
            for (int j = s.bits; j < dim; ++j)
                if (add[j][c])
                    fixed = false;
            if (fixed) {
                s.places.push_back(c);
                s.used |= Mask(1) << c;
            }
        }
        for (int c : s.places)
            for (int i = 0; i < 12; ++i)
                if (s.used >> links[c][i].cube & 1)
                    s.open[c] |= 1u << i;
    }
}
} // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    assert(argc == 3);
    geometry();
    int count;
    cin >> job >> dim >> count;
    assert(cin && dim > 0 && dim < 60 && count > 0);
    stages.resize(count);
    int prev = -1;
    for (auto &s : stages) {
        cin >> s.bits;
        assert(cin && prev < s.bits && s.bits <= dim);
        prev = s.bits;
    }
    assert(prev == dim);
    Field v = get_field();
    add.resize(dim);
    for (auto &x : add)
        x = get_field();
    cin >> ws;
    assert(cin.eof());
    prepare();
    auto started = chrono::steady_clock::now();
    int b = stages[0].bits;
    Word a = stoull(argv[1]), z = stoull(argv[2]);
    assert(a < z && z <= (Word(1) << b));
    // Scatter consecutive batches through the space of binary fields.
    // An odd multiplier gives a permutation modulo any power of two.
    Word old = 0;
    for (Word i = a; i < z; ++i) {
        Word x = (i * 1325007291 + 25833767) & ((Word(1) << b) - 1);
        for (Word q = old ^ x; q; q &= q - 1) {
            const auto &w = add[countr_zero(q)];
            for (int c = 0; c < cubes; ++c)
                v[c] ^= w[c];
        }
        test(v, x, 0);
        old = x;
    }
    Word ways = z - a;
    for (const auto &s : stages)
        if (s.bits < dim) {
            assert(ways == s.runs);
            cout << "stage " << s.bits << " " << s.places.size() << " " << s.runs << " "
                 << s.kept << '\n';
            int step = stages[&s - stages.data() + 1].bits - s.bits;
            ways = s.kept << step;
        }
    assert(ways == exact_runs);
    cout << "done " << job << " " << dim << " " << a << " " << z << " " << exact_runs << " "
         << tested << " " << hits << " " << nodes << " "
         << chrono::duration<double>(chrono::steady_clock::now() - started).count() << endl;
}
