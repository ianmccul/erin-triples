// Run only an external solver. No proof checking here.
// Usage: ./solve_lrat < instance.cnf | ./check_lrat instance.cnf
#include <cadical.hpp>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <climits>
#include <ctime>

static void require(bool ok, const char *what) {
    if (!ok) { std::fprintf(stderr, "ERROR: %s\n", what); std::exit(1); }
}

int main() {
    CaDiCaL::Solver solver;
    std::fprintf(stderr, "CaDiCaL %s\n", solver.version());
    require(solver.set("quiet", 1), "quiet");
    require(solver.set("binary", 0), "binary");
    require(solver.set("lrat", 1), "lrat");
    require(solver.trace_proof(stdout, "output.lrat"), "trace");
    int variables = 0;
    auto error = solver.read_dimacs(stdin, "input.cnf", variables, 1);
    if (error) require(false, error);
    const int status = solver.solve();
    solver.close_proof_trace();
    std::fprintf(stderr, "status %d in %.2f CPU seconds\n",
                 status, std::clock()/double(CLOCKS_PER_SEC));
    return status==20 ? 0 : 1;
}
