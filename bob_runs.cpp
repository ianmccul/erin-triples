// The upper bound on the number of bobs. See bob-runs.md and bob_runs.py.
#include "run_plans.hpp"
#include <string>

namespace {
using namespace runs;
using Action=std::array<Byte,70>;
Geometry geometry;
Source data;
Plans plans(geometry);
Solver solver(geometry);
std::vector<List> tables[42];
std::vector<Action> actions;

struct Totals {
    Bits classes=0, labelled=0, branched=0, nodes=0;
    int depth=0;
};
Totals stats[15];
bool only_layouts;

void prepare() {
    geometry.read();
    data.read();
    assert(data.shape.size()==35);
    for (int i=0; i<42; ++i) {
        plans.setup(i,data);
        if (only_layouts) continue;
        tables[i].resize(data.shape.size());
        for (int j=0; j<int(data.shape.size()); ++j)
            tables[i][j].make(geometry,i,data,j);
    }
    int count;
    std::cin >> count;
    assert(count==5040);
    actions.resize(count);
    for (auto& g : actions) {
        bool seen[70]{};
        for (auto& a : g) {
            int p;
            std::cin >> p;
            assert(p>=0 && p<70 && !seen[p]);
            seen[p]=true;
            a=p;
        }
    }
    assert(std::cin);
}

// If there is an empty triangle take one of its three vertices to
// the ordered pair 12 and sort the five heights there. Otherwise only
// the all-positive shape is possible. The group fixes neither labels
// nor the choice of directions at any solution under test.
void check(bool zeros) {
    Pattern anchor=zeros ? Pattern{0,1,1,2,2} : Pattern{1,1,1,1,2};
    std::vector<const Action*> bucket[42][35];
    Bits start=0;
    for (auto& g : actions) {
        // The images of the first five triangles have one vertex
        // in common. Find it and the necessary local pattern there.
        int hits=0;
        for (int v : geometry.tri[g[0]]) {
            Pattern p{-1,-1,-1,-1,-1};
            for (int k=0; k<5; ++k) for (int l=0; l<5; ++l)
                if (geometry.name[v][k]==g[l]) p[k]=anchor[l];
            auto it=std::find(data.shape.begin(),data.shape.end(),p);
            if (it==data.shape.end()) continue;
            int id=int(it-data.shape.begin());
            bucket[v][id].push_back(&g);
            if (v==0 && std::equal(g.begin(),g.begin()+5,Action{0,1,2,3,4}.begin()))
                start=Bits(1)<<id;
            ++hits;
        }
        assert(hits==1);
    }
    assert(start);
    auto choices=plans.all;
    for (int i=0; i<42; ++i) for (int j=0; j<35; ++j) {
        if (!bucket[i][j].empty()) assert(bucket[i][j].size()==(zeros ? 4 : 24));
        if (!zeros && bucket[i][j].empty()) choices[i] &= ~(Bits(1)<<j);
    }
    choices[0]=start;
    Bits inputs=0, weight=0;
    plans.enumerate(choices,[&](const Layout& p,const std::array<int,42>& ids) {
        ++inputs;
        int stabilizer=0, maps=0;
        for (int i=0; i<42; ++i) {
            for (auto g : bucket[i][ids[i]]) {
                // All maps in these buckets tie on the first five.
                int j=5;
                while (j<70 && p[(*g)[j]]==p[j]) ++j;
                if (j==70) ++stabilizer;
                else if (p[(*g)[j]]<p[j]) return;
                ++maps;
            }
        }
        int n=int(std::count(p.begin(),p.end(),0));
        assert((n!=0)==zeros && n<=14 && stabilizer>0);
        assert(maps==(zeros ? 12*n : 24*42));
        assert(5040%stabilizer==0 && maps%stabilizer==0);
        weight+=maps/stabilizer;
        auto& t=stats[n];
        ++t.classes;
        t.labelled+=5040/stabilizer;
        if (only_layouts) return;
        const List* selected[42];
        for (int i=0; i<42; ++i) selected[i]=&tables[i][ids[i]];
        if (solver.solve(selected)) {
            std::cerr<<"Surviving distribution ";
            for (int x : p) std::cerr<<x;
            std::cerr<<std::endl;
            std::exit(1);
        }
        t.nodes+=solver.nodes;
        t.branched+=solver.nodes>1;
        t.depth=std::max(t.depth,solver.max_depth);
    });
    assert(weight==inputs && inputs==(zeros ? 11815881 : 96));
    std::cout<<"Sorted first pair "<<(zeros ? "01122" : "11112")
             <<" inputs "<<inputs<<" orbit weight "<<weight<<std::endl;
}

void report() {
    Totals all;
    for (int n=0; n<=14; ++n) {
        const auto& v=stats[n];
        all.classes+=v.classes;
        all.branched+=v.branched;
        all.nodes+=v.nodes;
        all.labelled+=v.labelled;
        all.depth=std::max(all.depth,v.depth);
        std::cout<<"zero "<<n<<" orbits "<<v.classes<<" labelled "<<v.labelled
                 <<" branched "<<v.branched<<" nodes "<<v.nodes<<" depth "<<v.depth<<'\n';
    }
    assert(all.classes==112530 && all.labelled==563497545);
    std::cout<<"Total "<<all.classes<<" labelled "<<all.labelled;
    if (!only_layouts)
        std::cout<<" branched "<<all.branched<<" nodes "<<all.nodes<<" depth "<<all.depth;
    std::cout<<std::endl;
}
} // namespace

int main(int argc, char** argv) {
    only_layouts=argc==2 && std::string(argv[1])=="--layouts";
    assert(argc==1 || only_layouts);
    prepare();
    check(false);
    check(true);
    report();
}
