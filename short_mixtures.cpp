// Keep the parity agreements of two examples. The first always
// covers 5,002 rows in one or more blocks. See short-mixtures.md.
#include "near_domains.hpp"
#include <fstream>
#include <map>
#include <unordered_map>

namespace {
using namespace std;
constexpr int width = 840, equations = 770, lists = 184;
#ifdef ERIN_EXTRA
constexpr int pairs = 80;
#else
constexpr int pairs = 78;
#endif
using Key = array<uint16_t, cubes>;
using Counts = array<unsigned char, width>;

// The linear equations have 770 bits. A solution has 840 bits.
struct Bits {
    array<Word, 14> x{};
    void toggle(int i) { x[i / 64] ^= Word(1) << (i % 64); }
    unsigned bit(int i) const { return (x[i / 64] >> (i % 64)) & 1; }
    void add(const Bits &y) {
        for (int i = 0; i < 14; ++i)
            x[i] ^= y.x[i];
    }
    int highest() const {
        for (int i = 13; i >= 0; --i)
            if (x[i])
                return 64 * i + 63 - countl_zero(x[i]);
        return -1;
    }
};
Bits column[width];
int take[cubes][14];
Key compact(const Bits &x) {
    Key out{};
    for (int c = 0; c < cubes; ++c)
        for (int j = 0; j < 14; ++j)
            out[c] |= x.bit(take[c][j]) << j;
    return out;
}
void add(Key &a, const Key &b) {
    for (int c = 0; c < cubes; ++c)
        a[c] ^= b[c];
}

struct List {
    Bits rhs;
    Key restore{};
    vector<pair<int, Changes>> special;
    map<Counts, int> known;
};
// List 184 represents the full extent when checking the reverse direction.
List info[lists + 1];
bool restore;
int label[2 * pairs];
Bits small[2 * pairs];
vector<Bits> full;

void load() {
    read_geometry();
    int freq[width]{}, outcount[width]{};
    for (int c = 0; c < cubes; ++c)
        for (int j = 0; j < slots; ++j) {
            int q;
            cin >> q;
            assert(0 <= q && q < width);
            names[c][j] = q;
            ++freq[q];
            if (j < 12)
                ++outcount[q];
            if (j < 21 && j % 3 < 2)
                take[c][2 * (j / 3) + j % 3] = q;
        }
    for (int c = 0; c < cubes; ++c)
        for (int j = 0; j < slots; ++j)
            assert(names[c][j] == names[links[c][j].cube][links[c][j].slot]);
    for (int k : freq)
        assert(k == 2);
    for (int k : outcount)
        assert(k == 1);
    for (auto &v : column)
        for (int i = 0; i < 4; ++i) {
            int j;
            cin >> j;
            assert(0 <= j && j < equations && !v.bit(j));
            v.toggle(j);
        }
    for (int list = 0; list < lists; ++list) {
        auto &m = info[list];
        string rhs;
        cin >> rhs;
        assert(rhs.size() == equations && rhs.find_first_not_of("01") == string::npos);
        for (int j = 0; j < equations; ++j)
            if (rhs[j] == '1')
                m.rhs.toggle(j);
        Changes changes[cubes];
        for (int i = 0; i < 7; ++i) {
            int c, e;
            cin >> c >> e;
            assert(0 <= c && c < cubes && 0 <= e && e < 12);
            auto &v = changes[c];
            assert(!(v.omitted >> e & 1));
            if (i < 6)
                v.omitted |= 1 << e;
            else {
                v.special = e;
                cin >> v.in >> v.out;
                assert(0 <= v.in && v.in < 3 && 0 <= v.out && v.out < 3 && v.in != v.out);
            }
        }
        for (int c = 0; c < cubes; ++c)
            if (changes[c].any()) {
                m.special.emplace_back(c, changes[c]);
                unsigned p = changes[c].restored(0);
                for (int j = 0; j < 7; ++j)
                    m.restore[c] |= ((p >> (3 * j)) & 3) << (2 * j);
            }
    }
    for (int i = 0; i < 2 * pairs; ++i) {
        string line;
        cin >> label[i] >> line;
        assert(0 <= label[i] && label[i] < lists && line.size() == width);
        Counts n;
        Bits check;
        for (int j = 0; j < width; ++j) {
            n[j] = line[j] - '0';
            assert(n[j] <= 3);
            if (n[j] & 1) {
                small[i].toggle(j);
                check.add(column[j]);
            }
        }
        auto &m = info[label[i]];
        assert(check.x == m.rhs.x && m.known.emplace(n, i).second);
    }
    int count;
    cin >> count;
    assert(cin && (count == 0 || count == 8301));
    full.resize(count);
    for (auto &v : full) {
        string s;
        cin >> s;
        assert(s.size() == width && s.find_first_not_of("01") == string::npos);
        for (int j = 0; j < width; ++j)
            if (s[j] == '1')
                v.toggle(j);
    }
    if (restore) {
        auto &m = info[lists];
        for (int c = 0; c < cubes; ++c)
            for (int j = 0; j < 8; ++j)
                m.rhs.toggle(11 * c + j);
        for (int i = 0; i < 8301; ++i) {
            string s;
            cin >> s;
            assert(cin && s.size() == width && s.find_first_not_of("0123") == s.npos);
            Counts n;
            Bits check, parity;
            for (int j = 0; j < width; ++j) {
                n[j] = s[j] - '0';
                if (n[j] & 1) {
                    parity.toggle(j);
                    check.add(column[j]);
                }
            }
            assert(check.x == m.rhs.x && m.known.emplace(n, i).second);
            assert(full.empty() || parity.x == full[i].x);
        }
    }
    string extra;
    assert(!(cin >> extra));
}

// Gaussian elimination on the columns where two parities differ.
// Collect the nullspace basis and use the same pivots for all lists.
struct Matrix {
    Bits rows[equations], choice[equations];
    bool pivot[equations];
    vector<Key> nullspace;
    void prepare(const Bits &a, const Bits &b) {
        nullspace.clear();
        fill(begin(pivot), end(pivot), false);
        for (int j = 0; j < width; ++j) {
            if (a.bit(j) == b.bit(j))
                continue;
            Bits y = column[j], x;
            x.toggle(j);
            int k = reduce(y, x);
            if (k < 0)
                nullspace.push_back(compact(x));
            else {
                pivot[k] = true;
                rows[k] = y;
                choice[k] = x;
            }
        }
    }
    int reduce(Bits &y, Bits &x) const {
        while (true) {
            int k = y.highest();
            if (k < 0 || !pivot[k])
                return k;
            y.add(rows[k]);
            x.add(choice[k]);
        }
    }
} matrix;

// A modified cube is completely specified by its standard index,
// deleted edges and the two colours of the short group, if present.
unordered_map<Word, Domain> cache;
const Domain *adjust(const Changes &v, int k) {
    Word id = ((Word(v.omitted) * 13 + (v.special + 1)) * 4 + (v.in + 1)) * 4 + (v.out + 1);
    auto [it, fresh] = cache.try_emplace(id * signatures + k);
    if (fresh)
        v.filter(table[k], v.restored(table[k].parity), it->second);
    return &it->second;
}
Word hits, extra;
void show(int i, int j, int m, Word mask, const State &s) {
    cout << "hit " << i << ' ' << j << ' ' << m << ' ' << mask;
    for (int c = 0; c < cubes; ++c)
        cout << ' ' << active[c]->encoding[first(s.remaining[c])];
    cout << endl;
}

void test(int i, int j, int m, Word mask, const Key &key) {
    for (int c = 0; c < cubes; ++c)
        active[c] = &table[key[c]];
    for (const auto &[c, change] : info[m].special) {
        active[c] = adjust(change, key[c]);
        if (!active[c]->all)
            return;
    }
    State state;
    for (int c = 0; c < cubes; ++c)
        state[c] = active[c]->all;
    Queue q{(Mask(1) << cubes) - 1};
    exclude_reference = false;
    if (!search(state, q))
        return;
    ++hits;
    Counts n{};
    for (int c = 0; c < cubes; ++c) {
        auto &d = *active[c];
        for (int k = 0; k < 12; ++k) {
            bool low = state[c] & d.slot[k].small;
            assert(!low || !(state[c] & ~d.slot[k].small));
            int value = ((d.parity >> k) & 1) + (low ? 0 : 2);
            reference[c][k] = value;
            n[names[c][k]] = value;
        }
    }
    if (!info[m].known.count(n)) {
        ++extra;
        show(i, j, m, mask, state);
    }
    // Require that no other table of integer counts is possible at
    // this parity. This is checked for every surviving parity.
    exclude_reference = true;
    for (int c = 0; c < cubes; ++c)
        state[c] = active[c]->all;
    fill(begin(state.sent), end(state.sent), Mask(0));
    if (search(state, q)) {
        show(i, j, m, mask, state);
        cerr << "More than one table for a field. Enumerate this case separately." << endl;
        abort();
    }
}

void compare(int i, int j, bool profile) {
    const Bits &a = small[2 * i];
    const Bits &b = full.empty() ? small[j] : full[j];
    matrix.prepare(a, b);
    int d = matrix.nullspace.size();
    assert(0 <= d && d < 63);
    hits = extra = nodes = leaves = 0;
    vector<int> valid;
    int start = restore ? lists : 0;
    int end = restore ? lists + 1 : lists;
    for (int m = start; m < end; ++m) {
        Bits y = info[m].rhs, x;
        y.add(info[label[2 * i]].rhs);
        if (matrix.reduce(y, x) >= 0)
            continue;
        valid.push_back(m);
        if (profile)
            continue;
        if (cache.size() >= 100000)
            cache.clear();
        x.add(a);
        Key key = compact(x);
        add(key, info[m].restore);
        for (Word t = 0; t < (Word(1) << d); ++t) {
            if (t)
                add(key, matrix.nullspace[countr_zero(t)]);
            test(i, j, m, t ^ (t >> 1), key);
        }
    }
    if (!restore || !full.empty())
        assert(!valid.empty() && (profile || hits > 0));
    if (!profile)
        cout << "check " << hits << ' ' << extra << ' ' << nodes << ' ';
    cout << i << ' ' << j << ' ' << d;
    for (int m : valid)
        cout << ' ' << m;
    cout << '\n';
}
} // namespace

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 3 || argc == 4);
    int first = stoi(argv[1]), stop = stoi(argv[2]);
    assert(0 <= first && first < stop && stop <= pairs);
    restore = argc == 4 && string(argv[3]) == "--restore";
    bool profile = argc == 4 && string(argv[3]) == "--profile";
    assert(argc == 3 || profile || restore);
    load();
    for (int i = first; i < stop; ++i) {
        int n = full.empty() ? 2 * pairs : int(full.size());
        for (int j = full.empty() ? 2 * i + 1 : 0; j < n; ++j)
            compare(i, j, profile);
        cout.flush();
    }
}
