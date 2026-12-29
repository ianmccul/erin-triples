// C++20 backtracking at fixed joint-count parities. See joint-parity.md.
#include "parity_domains.hpp"

namespace {
// First mode. Only the sets with a nonzero change in a balance modulo
// two enter this support. The Python driver adds the zero-balance changes.
namespace supports {
std::array<Word, sites> face;
std::array<int, sites> chosen;
int limit;

void generate(int n, int depth, int start, Word seen, Word shared) {
    if (depth == n) {
        int cost = 0;
        for (int j = 0; j < n; ++j) {
            int m = std::popcount(face[chosen[j]] & shared);
            if (m < 2) return;
            cost += 12 - 2*m; // weights >= 8,6,4 for 2,3,4 available faces
            if (cost > limit) return;
        }
        for (int j = 0; j < n; ++j) std::cout << chosen[j] << ' ';
        std::cout << '\n';
        return;
    }
    // A new four-set can cover at most four currently unpaired faces.
    int unpaired = std::popcount(seen & ~shared);
    if (4*n + 2*(unpaired - 4*(n-depth)) > limit) return;
    for (int i = start; i <= sites - (n-depth); ++i) {
        chosen[depth] = i;
        generate(n, depth+1, i+1, seen | face[i], shared | (seen & face[i]));
    }
}

void run() {
    std::cin >> limit;
    assert(4 <= limit && limit <= 4*sites);
    for (Word& f : face) {
        std::cin >> f;
        assert(std::popcount(f) == 4);
    }
    assert(std::cin);
    for (int n = 3; n <= limit / 4; ++n) generate(n, 0, 0, 0, 0);
}
} // namespace supports

void run() {
    read_geometry();
    int changes, batches;
    std::cin >> changes >> batches;
    assert(changes >= 0 && batches > 0);
    std::vector<Field> deltas(changes);
    for (auto& d : deltas) d = get_field();
    for (int step = 0; step < batches; ++step) {
        int kind, count;
        std::cin >> kind >> count;
        assert(count >= 1);
        const Field base = get_field();
        if (kind > 0) {
            for (auto& row : reference) for (int& n : row) std::cin >> n;
        }
        nodes = leaves = 0;
        if (solve(base, Field{}, kind > 0)) return;
        assert(leaves == (kind > 0 ? 1u : 0u));
        for (int j = 0; j < count; ++j) {
            Field field = get_field();
            for (const auto& d : deltas) if (solve(field, d, false)) return;
        }
        std::cout << "complete " << kind << ' ' << std::uint64_t(count)*changes
                  << ' ' << nodes << std::endl;
    }
    assert(std::cin);
}

// Third mode. Fix the face sums of joint parities on every front cube.
// The remaining vectors form an affine space of dimension 27. See
// face-parity.md and face_parity.py for the proof and input generation.
namespace faces {
constexpr int dim = 27, total = 1 << dim, block = 1 << 9;
std::array<Field, block> lookup[3];

struct Action {
    int images[3][block]{};
    void read() {
        std::cin >> images[0][0];
        assert(0 <= images[0][0] && images[0][0] < total);
        for (int b = 0; b < 3; ++b)
            for (int step = 1; step < block; step *= 2) {
                int col;
                std::cin >> col;
                assert(col > 0 && col < total);
                for (int j = 0; j < step; ++j) images[b][step+j] = images[b][j] ^ col;
            }
        assert(std::cin);
    }
    int operator()(int i) const {
        return images[0][i & 511] ^ images[1][(i >> 9) & 511] ^ images[2][i >> 18];
    }
};

struct Orbits {
    std::vector<Word> seen = std::vector<Word>(total/64);
    std::vector<int> list;
    std::vector<Action> generators;
    std::uint64_t counted = 0;
    int orbits = 0;

    bool marked(int i) const { return (seen[i/64] >> (i%64)) & 1; }
    void add(int i) {
        if (!marked(i)) {
            seen[i/64] |= Word(1) << (i%64);
            list.push_back(i);
        }
    }
    void visit(int i) {
        assert(!marked(i));
        list.clear();
        add(i);
        for (std::size_t j = 0; j < list.size(); ++j)
            for (const auto& g : generators) add(g(list[j]));
        counted += list.size();
        ++orbits;
    }
};

Field offset(int code) {
    Field f{};
    for (int b = 0; b < 3; ++b, code >>= 9) {
        const auto& a = lookup[b][code & 511];
        for (int c = 0; c < cubes; ++c) f[c] ^= a[c];
    }
    return f;
}

void run() {
    read_geometry();
    for (int b = 0; b < 3; ++b)
        for (int step = 1; step < block; step *= 2) {
            Field f = get_field();
            for (int j = 0; j < step; ++j)
                for (int c = 0; c < cubes; ++c)
                    lookup[b][step+j][c] = lookup[b][j][c] ^ f[c];
        }
    for (;;) {
        int kind, refs, gens;
        std::cin >> kind;
        assert(std::cin);
        if (!kind) return;
        std::cin >> refs >> gens;
        assert(std::cin && refs >= 0 && gens >= 0);
        Field base = get_field();
        Orbits orbit;
        orbit.generators.resize(gens);
        for (auto& g : orbit.generators) g.read();
        nodes = leaves = 0;
        for (int j = 0; j < refs; ++j) {
            int code, expected;
            std::cin >> code >> expected;
            assert(0 <= code && code < total);
            for (auto& row : reference) for (int& n : row) std::cin >> n;
            assert(std::cin);
            orbit.visit(code);
            assert(int(orbit.list.size()) == expected);
            if (solve(base, offset(code), true)) return;
            assert(leaves == unsigned(j+1));
        }
        for (int code = 0; code < total; ++code) {
            if (orbit.marked(code)) continue;
            orbit.visit(code);
            if (solve(base, offset(code), false)) return;
            if (orbit.orbits % 500000 == 0)
                std::cout << "progress " << kind << ' ' << orbit.orbits << ' '
                          << orbit.counted << ' ' << nodes << std::endl;
        }
        assert(orbit.counted == total);
        std::cout << "complete " << kind << ' ' << orbit.orbits << ' '
                  << orbit.counted << ' ' << nodes << std::endl;
    }
}
} // namespace faces

// Search a linear subspace about the all-ones field. The input gives the
// action of every element of a group on its free coordinates, including
// the identity. Independent intervals make the large cases reproducible.
namespace subspace {
constexpr int width = 10, blocks = 4, step = 1 << width;
std::array<std::array<Field, step>, blocks> columns;
struct Action {
    Word image[blocks][step]{};
    Word operator()(Word code) const {
        Word z = 0;
        for (int j = 0; j < blocks; ++j, code >>= width) z ^= image[j][code & (step-1)];
        return z;
    }
};

struct Section {
    Mask keep = (Mask(1) << cubes) - 1;
    Word block = 1, last = ~Word(0);
    bool admit = true;
    void add(const Field& column) {
        // Keep at least 50 cubes. Fields differing only in these low
        // coordinates have exactly the same parity data on the section.
        Mask next = keep;
        for (int i = 0; i < cubes; ++i)
            if (column[i]) next &= ~(Mask(1) << i);
        if (size(next) < 50) return;
        keep = next;
        block *= 2;
    }
    bool test(Word code, const Field& delta) {
        if (block < 4) return true;
        Word key = code & -block;
        if (key != last) {
            last = key;
            State s{};
            for (int c = 0; c < cubes; ++c) {
                if ((keep >> c) & 1) {
                    active[c] = &table[(signatures-1) ^ delta[c]];
                    s[c] = active[c]->all;
                } else active[c] = nullptr;
            }
            partial_limit = nodes + 200;
            exclude_reference = false;
            admit = search<0, cubes, true>(s, Queue{keep});
        }
        return admit;
    }
};

struct Reference {
    Word code;
    decltype(reference) counts;
};

void run() {
    read_geometry();
    Field ones;
    ones.fill(signatures-1);
    for (;;) {
        int id, dim, order, refs;
        std::cin >> id;
        assert(std::cin);
        if (id < 0) return;
        std::cin >> dim >> order >> refs;
        assert(std::cin && 0 <= dim && dim <= width*blocks && order > 0 && refs >= 0);
        Word limit = Word(1) << dim;
        Section section;
        std::vector<Action> group(order);
        for (auto& g : group) {
            for (int i = 0; i < dim; ++i) {
                Word v;
                std::cin >> v;
                assert(std::cin && v && v < limit);
                auto& row = g.image[i/width];
                int u = 1 << (i % width);
                for (int j = 0; j < u; ++j) row[u+j] = row[j] ^ v;
            }
        }
        for (int i = 0; i < dim; ++i) {
            Field col = get_field();
            if (66 <= id && id <= 72 && section.block == (Word(1) << i)) section.add(col);
            auto& row = columns[i/width];
            int u = 1 << (i % width);
            for (int j = 0; j < u; ++j)
                for (int c = 0; c < cubes; ++c) row[u+j][c] = row[j][c] ^ col[c];
        }
        if (section.block > 1) {
            for (int c = 0; c < cubes; ++c) {
                internal[c] = 0;
                for (int j = 0; j < 12; ++j)
                    if ((section.keep >> links[c][j].cube) & 1) internal[c] |= 1u << j;
            }
        }
        std::vector<Reference> known(refs);
        for (int i = 0; i < refs; ++i) {
            std::cin >> known[i].code;
            assert(known[i].code < limit && (i == 0 || known[i-1].code < known[i].code));
            for (auto& row : known[i].counts) for (int& n : row) std::cin >> n;
            assert(std::cin);
        }
        for (;;) {
            Word start, end;
            std::cin >> start >> end;
            assert(std::cin);
            if (start == end) break;
            assert(start < end && end <= limit);
            nodes = leaves = 0;
            section.last = ~Word(0);
            Word tested = 0, covered = 0;
            int next = 0;
            while (next < refs && known[next].code < start) ++next;
            int first_ref = next;
            for (Word code = start; code < end; ++code) {
                int fixed = 0;
                for (const auto& g : group) {
                    Word v = g(code);
                    if (v < code) { fixed = 0; break; }
                    fixed += v == code;
                }
                if (!fixed) continue;
                assert(order % fixed == 0);
                covered += order/fixed;
                ++tested;
                Field delta{};
                Word v = code;
                for (int i = 0; i < blocks; ++i, v >>= width) {
                    const auto& col = columns[i][v & (step-1)];
                    for (int c = 0; c < cubes; ++c) delta[c] ^= col[c];
                }
                bool check_counts = next < refs && known[next].code == code;
                if (check_counts) reference = known[next++].counts;
                if (section.test(code, delta) && solve(ones, delta, check_counts)) return;
            }
            assert((next == refs || known[next].code >= end) && leaves == Word(next-first_ref));
            std::cout << "interval " << id << ' ' << start << ' ' << end << ' '
                      << tested << ' ' << covered << ' ' << nodes << ' ' << leaves << std::endl;
        }
    }
}
} // namespace subspace

// Mixing parities, exceptional case. Split by whether the treble
// belongs to the front three. At the cut require count one but
// postpone the exclusion of forbidden partners until the final test.
// For one distinguished bell, retain every possible *integer* table
// on the front 30 cubes. One witness per table is enough to reconstruct
// the complete lists of possible colourings at those counts.
int front_tables(State& state, Queue q) {
    if (!propagate<0,30>(state,q)) return 0;
    int best = 129, pick = -1;
    Mask low = 0;
    for (int c = 0; c < 30; ++c) {
        unsigned pending = unsigned(~state.sent[c] & ~(state.sent[c] >> slots)) & 4095;
        int n = size(state[c]);
        if (pending && n < best) {
            pick = c;
            best = n;
            low = state[c] & active[c]->slot[std::countr_zero(pending)].small;
        }
    }
    if (pick < 0) {
        if (!search<0,30>(state,Queue{})) return 0;
        std::cout << "pattern ";
        for (int c = 0; c < 30; ++c) {
            const auto& d = *active[c];
            for (int j = 0; j < 12; ++j) {
                Mask a = state[c] & d.slot[j].small;
                assert(!a || a == state[c]);
                std::cout << ((d.parity >> j & 1) + (a ? 0 : 2));
            }
        }
        for (int c = 0; c < 30; ++c)
            std::cout << " " << active[c]->encoding[first(state[c])];
        std::cout << "\n";
        return 1;
    }
    assert(low && low != state[pick]);
    State child = state;
    child[pick] = low;
    state[pick] ^= low;
    Queue changed;
    changed.add(pick);
    int a = front_tables(child,changed);
    return a + front_tables(state,changed);
}

template<int begin, int end>
bool possible(const Field& base, const Field& delta, bool enumerate = false) {
    State state{};
    for (int c = begin; c < end; ++c) {
        active[c] = &table[base[c] ^ delta[c]];
        state[c] = active[c]->all;
        for (int j = 0; j < slots; ++j) {
            int z = links[c][j].cube;
            if (z >= begin && z < end) continue;
            assert((active[c]->parity >> j) & 1);
            state[c] &= active[c]->slot[j].small;
        }
        if (!state[c]) return false;
    }
    exclude_reference = false;
    Queue q{(Mask(1) << end) - (Mask(1) << begin)};
    if (enumerate) {
        assert(begin == 0 && end == 30);
        return front_tables(state, q) > 0;
    }
    return search<begin, end>(state, q);
}

void split_search(bool enumerate = false) {
    read_geometry();
    int begin, end, dim;
    std::cin >> begin >> end >> dim;
    assert((begin == 0 && end == 30 && dim == 15) ||
           (begin == 0 && end == 50 && dim == 8) ||
           (begin == 30 && end == 70 && dim == 26));
    Field base = get_field();
    Field delta{};
    std::vector<Field> flip(dim);
    for (int i = 0; i < dim; ++i) {
        flip[i] = get_field();
        if (i) for (int c = 0; c < cubes; ++c) flip[i][c] ^= flip[i-1][c];
    }
    Word count = 0, start, stop;
    std::cin >> start >> stop;
    assert(std::cin && start < stop && stop <= (Word(1) << dim));
    for (Word t = start; t < stop; ++t) {
        if (t == start) {
            for (int i = 0; i < dim; ++i)
                if (t >> i & 1)
                    for (int c = begin; c < end; ++c)
                        delta[c] ^= flip[i][c] ^ (i ? flip[i-1][c] : 0);
        } else {
            const auto& f = flip[std::countr_zero(t)];
            for (int c = begin; c < end; ++c) delta[c] ^= f[c];
        }
        bool ok = begin ? possible<30, 70>(base, delta) :
                  end == 30 ? possible<0, 30>(base, delta, enumerate) : possible<0, 50>(base, delta);
        if (ok) {
            ++count;
            std::cout << "survive " << t << std::endl;
        }
    }
    std::cout << "complete " << start << ' ' << stop << ' ' << count << ' '
              << nodes << std::endl;
}

// An affine set specified by a base signature and independent changes.
// The order of the changes is also the order of the code bits.
void affine_search() {
    read_geometry();
    for (;;) {
        int key, dim, refs;
        std::cin >> key;
        assert(std::cin);
        if (key < 0) return;
        std::cin >> dim >> refs;
        assert(std::cin && 0 <= dim && dim <= 40 && refs >= 0);
        Field base = get_field();
        std::vector<Field> flip(dim);
        for (int i = 0; i < dim; ++i) {
            flip[i] = get_field();
            if (i) for (int c = 0; c < cubes; ++c) flip[i][c] ^= flip[i-1][c];
        }
        Word limit = Word(1) << dim;
        std::vector<subspace::Reference> known(refs);
        for (int i = 0; i < refs; ++i) {
            std::cin >> known[i].code;
            assert(known[i].code < limit && (!i || known[i-1].code < known[i].code));
            for (auto& row : known[i].counts) for (int& n : row) std::cin >> n;
            assert(std::cin);
        }
        nodes = leaves = 0;
        int next = 0;
        Field delta{};
        for (Word t = 0; t < limit; ++t) {
            if (t) {
                const auto& f = flip[std::countr_zero(t)];
                for (int c = 0; c < cubes; ++c) delta[c] ^= f[c];
            }
            bool skip = next < refs && known[next].code == t;
            if (skip) reference = known[next++].counts;
            if (solve(base, delta, skip)) return;
        }
        assert(next == refs && leaves == Word(refs));
        std::cout << "complete " << key << ' ' << limit << ' ' << nodes
                  << ' ' << leaves << std::endl;
    }
}
} // namespace

int main(int argc, char** argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    if (argc == 2 && std::string(argv[1]) == "--supports") supports::run();
    else if (argc == 2 && std::string(argv[1]) == "--faces") faces::run();
    else if (argc == 2 && std::string(argv[1]) == "--subspace") subspace::run();
    else if (argc == 2 && std::string(argv[1]) == "--affine") affine_search();
    else if (argc == 2 && std::string(argv[1]) == "--split") split_search();
    else if (argc == 2 && std::string(argv[1]) == "--front") split_search(true);
    else if (argc == 1) run();
    else return 2;
}
