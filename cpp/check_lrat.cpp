// Check a stream of LRAT additions with positive hints using unit propagation.
// No dependency on a SAT solver. Input is a header and one clause per line.
// Usage: ./check_lrat instance.cnf < trace.lrat
#include <charconv>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <string_view>
#include <vector>

using Clause = std::vector<int>;
static unsigned long line;
static void require(bool ok, const char* why) {
    if (!ok) {
        std::cerr << "Line " << line << ": " << why << '\n';
        std::exit(1);
    }
}

struct Tokens {
    std::string_view s;
    char next() {
        while (!s.empty() && (s.front()==' ' || s.front()=='\r' || s.front()=='\t'))
            s.remove_prefix(1);
        return s.empty()? '\0': s.front();
    }
    int number() {
        require(next()!=0, "missing number");
        int n;
        auto a = std::from_chars(s.data(), s.data()+s.size(), n);
        require(a.ec==std::errc{}, "expected integer");
        s.remove_prefix(a.ptr-s.data());
        return n;
    }
    void end() { require(!next() && s.empty(), "trailing data"); }
};

int main(int argc, char** argv) {
    require(argc==2, "supply an input CNF");
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::ifstream file(argv[1]);
    std::string text;
    require(std::getline(file,text) && text.starts_with("p cnf "), "missing header");
    Tokens header{text};
    header.s.remove_prefix(6);
    const int n=header.number(), m=header.number();
    header.end();
    require(n>0 && m>0, "bad CNF size");
    std::vector<Clause> clauses(1); // ids begin with 1
    auto read_clause = [&](Tokens& t) {
        Clause c;
        while (int x = t.number()) {
            require(x>=-n && x<=n, "literal out of range");
            c.push_back(x);
        }
        return c;
    };
    for (int i=0; i<m; ++i) {
        ++line;
        require(bool(std::getline(file,text)), "missing input clause");
        Tokens t{text};
        clauses.push_back(read_clause(t));
        require(!clauses.back().empty(), "empty input clause");
        t.end();
    }
    require(!std::getline(file,text) && file.eof(), "bad end of CNF");

    std::vector<int> value(size_t(n)+1); // signed literal set true, or zero
    std::vector<int> trail;
    auto assume = [&](int x) {
        int& v=value[std::abs(x)];
        if (v) return v==x;
        v=x;
        trail.push_back(std::abs(x));
        return true;
    };
    line=0;
    unsigned long long additions=0, hints=0;
    while (std::getline(std::cin,text)) {
        ++line;
        Tokens t{text};
        const int id=t.number();
        if (t.next()=='d') {
            // Deletions only save storage. A deleted clause can never be used.
            t.s.remove_prefix(1);
            while (int d=t.number()) {
                require(d>0 && size_t(d)<clauses.size(), "bad deletion");
                Clause{}.swap(clauses[d]);
            }
            t.end();
            continue;
        }
        require(id>0 && size_t(id)>=clauses.size(), "bad addition id");
        Clause c=read_clause(t);
        // The new clause follows if making each of its literals false
        // forces a contradiction using only earlier clauses.
        bool conflict=false;
        for (int x:c) if (!assume(-x)) conflict=true;
        while (int h=t.number()) {
            require(h>0 && size_t(h)<clauses.size() && !clauses[h].empty(),
                    "missing clause or unsupported hint");
            ++hints;
            if (conflict) continue;
            int unit=0;
            for (int x:clauses[h]) {
                const int v=value[std::abs(x)];
                require(v!=x, "satisfied hint");
                if (!v) {
                    require(!unit || unit==x, "non-unit hint");
                    unit=x;
                }
            }
            if (!unit) conflict=true;
            else require(assume(unit), "inconsistent propagation");
        }
        t.end();
        require(conflict, "no contradiction");
        ++additions;
        if (c.empty()) {
            std::cout << "Verified the empty clause from " << m << " clauses on "
                      << n << " variables, " << additions << " additions and "
                      << hints << " hints.\n";
            // Later lines cannot undo this deduction.
            while (std::getline(std::cin,text)) {}
            return 0;
        }
        for (int i:trail) value[i]=0;
        trail.clear();
        clauses.resize(size_t(id)+1);
        clauses[id].swap(c);
    }
    require(false, "no empty clause");
}
