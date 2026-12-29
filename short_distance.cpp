// Compare a low-weight difference with all known tables at 5,002.
// Read standard output from near_distance.cpp --dump. See short-distance.md.
#include "near_domains.hpp"
#include <charconv>
#include <deque>
#include <fstream>
#include <sstream>

namespace {
using namespace std;
#ifdef ERIN_EXTRA
constexpr int sources = 2, lists = 192;
#else
constexpr int sources = 78, lists = 192;
#endif
using Key = array<uint16_t, cubes>;
Key basis_key[sites][slots], base[sources];
int short_cube = -1;
Changes hole[lists][cubes], starts[sources];

int compact(unsigned x) {
    int y = 0;
    for (int i = 0; i < 7; ++i)
        y |= ((x >> (3*i)) & 3) << (2*i);
    return y;
}

void load(const char* path) {
    ifstream in(path);
    assert(in);
    auto* old = cin.rdbuf(in.rdbuf());
    read_geometry();
    cin.rdbuf(old);
    int count[840]{};
    for (int c = 0; c < cubes; ++c) {
        for (int j = 0; j < slots; ++j) {
            int q;
            in >> q;
            assert(in && 0 <= q && q < 840);
            names[c][j] = q;
            ++count[q];
            basis_key[q/24][q%24][c] |= compact(1u << j);
        }
    }
    for (int n : count)
        assert(n == 2);
    for (int c = 0; c < cubes; ++c)
        for (int j = 0; j < slots; ++j) {
            auto t = links[c][j];
            assert(names[c][j] == names[t.cube][t.slot]);
        }
    for (int i = 0; i < sources; ++i) {
        auto& v = starts[i];
        int c;
        string s;
        in >> c >> v.special >> v.in >> v.out >> s;
        assert(in && 0 <= c && c < cubes && 0 <= v.special && v.special < 12);
        assert(0 <= v.in && v.in < 3 && 0 <= v.out && v.out < 3 && v.in != v.out);
        if (!i)
            short_cube = c;
        assert(short_cube == c && s.size() == 840 && s.find_first_not_of("01") == s.npos);
        for (int a = 0; a < cubes; ++a) {
            unsigned p = 0;
            for (int j = 0; j < slots; ++j)
                p |= unsigned(s[names[a][j]] - '0') << j;
            base[i][a] = compact(p);
        }
    }
    for (auto& t : hole)
        for (int j = 0; j < 6; ++j) {
            int c, e;
            in >> c >> e;
            assert(in && 0 <= c && c < cubes && 0 <= e && e < 12);
            assert(!(t[c].omitted >> e & 1));
            t[c].omitted |= 1 << e;
        }
    string extra;
    assert(!(in >> extra));
}

// Each special edge is in the same front cube. Cache its modified
// domains separately for each possible short start.
struct Changed {
    int c;
    Changes v;
    const Domain* known[signatures];
    void init(int j, const Changes& u) {
        c = j;
        v = u;
        fill(begin(known), end(known), nullptr);
    }
};
Changed first_cube[12], other[6];
deque<Domain> store;
struct Case {
    Key x;
    int source;
    Changed* entry;
};
Case records[sources];
int used, others;
Word checked, hits;
int id;

void prepare(int k) {
    id = k;
    used = others = 0;
    nodes = leaves = checked = hits = 0;
    store.clear();
    const auto& t = hole[id];
    Key add{};
    for (int c = 0; c < cubes; ++c)
        if (c != short_cube && t[c].omitted) {
            assert(others < 6);
            other[others++].init(c, t[c]);
            add[c] = compact(t[c].restored(0));
        }
    bool seen[12]{};
    for (int i = 0; i < sources; ++i) {
        Changes v = starts[i];
        v.omitted = t[short_cube].omitted;
        if (v.omitted >> v.special & 1)
            continue;
        Changed& s = first_cube[v.special];
        if (!seen[v.special]) {
            s.init(short_cube, v);
            seen[v.special] = true;
        }
        assert(v.in == s.v.in && v.out == s.v.out);
        add[short_cube] = compact(v.restored(0));
        Case& r = records[used++];
        r.entry = &s;
        r.source = i;
        for (int c = 0; c < cubes; ++c)
            r.x[c] = add[c] ^ base[i][c];
    }
    assert(used);
}

bool adjust(const Key& y, Changed& change) {
    int c = change.c;
    int h = y[c];
    auto& z = change.known[h];
    if (!z) {
        Domain& d = store.emplace_back();
        const auto& v = change.v;
        v.filter(table[h], v.restored(table[h].parity), d);
        z = &d;
    }
    active[c] = z;
    return bool(z->all);
}

void try_one(const Key& delta, int weight, const Case& a) {
    ++checked;
    Key y;
    for (int c = 0; c < cubes; ++c)
        y[c] = delta[c] ^ a.x[c];
    for (int c = 0; c < cubes; ++c)
        active[c] = &table[y[c]];
    if (!adjust(y, *a.entry))
        return;
    for (int k = 0; k < others; ++k)
        if (!adjust(y, other[k]))
            return;
    State w;
    for (int c = 0; c < cubes; ++c)
        w[c] = active[c]->all;
    Queue q{(Mask(1) << cubes)-1};
    exclude_reference = false;
    if (!search(w, q))
        return;
    ++hits;
    cout << "match " << id << ' ' << weight << ' ' << a.source;
    for (int c = 0; c < cubes; ++c) {
        const auto& d = *active[c];
        cout << ' ' << d.encoding[first(w[c])];
        for (int j = 0; j < 12; ++j) {
            bool low = w[c] & d.slot[j].small;
            assert(!low || !(w[c] & ~d.slot[j].small));
            reference[c][j] = ((d.parity >> j) & 1) + 2*!low;
        }
        w[c] = d.all;
        w.sent[c] = 0;
    }
    cout << endl;
    exclude_reference = true;
    if (search(w, q)) {
        cerr << "More than one count table at this field" << endl;
        abort();
    }
}

int read_number(const char*& p, const char* stop) {
    if (*p == ' ')
        ++p;
    int n = -1;
    const auto t = from_chars(p, stop, n);
    assert(t.ec == errc() && n >= 0);
    p = t.ptr;
    return n;
}

int radius;
Word freq[81];

void process(const string& line) {
    const char* p = line.data();
    const char* end = p + line.size();
    int k = read_number(p, end);
    int w = read_number(p, end);
    assert(k == id && w <= radius && !(w%2));
    int last = -1, cost = 0;
    Key delta{};
    while (p < end) {
        int i = read_number(p, end);
        unsigned x = read_number(p, end);
        assert(last < i && i < sites && x && x < (1u << slots));
        last = i;
        cost += popcount(x);
        for (; x; x &= x-1) {
            const auto& v = basis_key[i][countr_zero(x)];
            for (int c = 0; c < cubes; ++c)
                delta[c] ^= v[c];
        }
    }
    assert(cost == w);
    ++freq[w];
    for (int i = 0; i < used; ++i)
        try_one(delta, w, records[i]);
}

void finish(const string& line) {
    istringstream s(line);
    int k, length;
    string tag;
    s >> tag >> k >> length;
    assert(s && tag == "complete" && k == id && length == 5002);
    Word a;
    for (int i = 0; i < 8; ++i) {
        s >> a;
        assert(s && (i < 3 || a == 0));
    }
    cout << "finished " << id << ' ' << radius << ' ' << used << ' '
         << checked << ' ' << nodes << ' ' << hits;
    Word total = 0;
    for (int w = 0; w <= radius; ++w)
        if (freq[w]) {
            string text;
            s >> text;
            assert(text == to_string(w)+":"+to_string(freq[w]));
            cout << ' ' << text;
            total += freq[w];
            freq[w] = 0;
        }
    assert(total*used == checked);
    assert(!(s >> tag));
    cout << endl;
}
} // namespace

int main(int argc, char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc == 5);
    load(argv[1]);
    radius = stoi(argv[2]);
    int lo = stoi(argv[3]), hi = stoi(argv[4]);
    assert(0 <= radius && radius <= 80 && 0 <= lo && lo <= hi && hi < lists);
    for (int k = lo; k <= hi; ++k) {
        prepare(k);
        string line;
        for (;;) {
            if (!getline(cin, line) || line.empty())
                return 1;
            if (line.starts_with("complete")) {
                finish(line);
                break;
            }
            process(line);
        }
    }
    string extra;
    assert(!(cin >> extra));
}
