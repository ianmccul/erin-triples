// The case of 255 plains and no all-bob block. See bob-runs.md.
#include "run_plans.hpp"
#include <cstdlib>
#include <map>
#include <set>

namespace {
using namespace runs;
using Action = std::array<int,70>;
using Section = std::array<int,12>;
Geometry geometry;
Source data[6];
int kind[42], incident[12];
std::vector<Action> group;
Solver solver(geometry);

struct Anchor {
    int key;
    std::array<int,3> ids;
    std::vector<const Action*> stabilizer;
};
int anchor_id=0;

void read_input() {
    geometry.read();
    for (auto& i : kind) std::cin >> i;
    for (auto& p : data) p.read();
    for (int& t : incident) std::cin >> t;
    group.resize(72);
    for (auto& g : group) {
        for (int& t : g) std::cin >> t;
        assert(g[0]==0);
        Section image{};
        for (int j=0; j<12; ++j) image[j]=g[incident[j]];
        std::sort(image.begin(),image.end());
        assert(std::equal(image.begin(),image.end(),incident));
    }
    assert(std::cin);
    for (int v=0; v<42; ++v) {
        int n=0;
        for (int j : geometry.name[v]) n+=std::find(incident,incident+12,j)!=incident+12;
        assert((kind[v]==2 && n==4 && geometry.name[v][0]==0) ||
               (kind[v]==1 && n==1) || (kind[v]==0 && n==0));
    }
}

std::vector<Anchor> representatives(int h) {
    // The three exceptional ordered pairs meet only at the central
    // triangle. Their other twelve heights are on distinct triples.
    const auto& shapes=data[h+2].shape;
    int n=int(shapes.size());
    Bits mass=0;
    std::vector<Anchor> out;
    for (int a=0; a<n; ++a) for (int b=0; b<n; ++b) for (int c=0; c<n; ++c) {
        Anchor x{0,{a,b,c},{}};
        Layout values{};
        for (int j=0; j<3; ++j) {
            int v=geometry.tri[0][j];
            const auto& p=shapes[x.ids[j]];
            assert(p[0]==h);
            for (int u=0; u<5; ++u) values[geometry.name[v][u]]=p[u];
        }
        bool least=true;
        for (const auto& g : group) {
            int j=0;
            while (j<12 && values[g[incident[j]]]==values[incident[j]]) ++j;
            if (j==12) x.stabilizer.push_back(&g);
            else if (values[g[incident[j]]]<values[incident[j]]) {
                least=false;
                break;
            }
        }
        if (!least) continue;
        assert(!x.stabilizer.empty() && 72%x.stabilizer.size()==0);
        mass+=72/x.stabilizer.size();
        x.key=++anchor_id;
        out.push_back(x);
    }
    assert(mass==Bits(n)*n*n);
    return out;
}

struct Totals {
    Bits inputs=0, weighted=0, classes=0, labelled=0, branches=0, nodes=0;
    int depth=0;
};

void check(int h, const std::vector<Anchor>& anchors, const std::set<int>& keep) {
    if (keep.size() && std::none_of(anchors.begin(),anchors.end(),
            [&](const auto& a){return keep.count(a.key);})) return;
    Plans plans(geometry);
    std::vector<List> table[42];
    for (int v=0; v<42; ++v) {
        const Source& src=data[kind[v]==2 ? h+2 : kind[v]];
        plans.setup(v,src);
        table[v].resize(src.shape.size());
        for (int k=0; k<int(src.shape.size()); ++k) table[v][k].make(geometry,v,src,k);
    }
    for (const Anchor& x : anchors) {
        if (keep.size() && !keep.count(x.key)) continue;
        auto choices=plans.all;
        for (int j=0; j<3; ++j) choices[geometry.tri[0][j]]=Bits(1)<<x.ids[j];
        Totals t;
        plans.enumerate(choices,[&](const Layout& p,const std::array<int,42>& ids) {
            ++t.inputs;
            int stabilizer=0;
            for (auto g : x.stabilizer) {
                int j=0;
                while (j<70 && p[(*g)[j]]==p[j]) ++j;
                if (j==70) ++stabilizer;
                else if (p[(*g)[j]]<p[j]) return;
            }
            assert(stabilizer>0 && x.stabilizer.size()%stabilizer==0);
            t.weighted+=x.stabilizer.size()/stabilizer;
            ++t.classes;
            t.labelled+=72/stabilizer;
            const List* selected[42];
            for (int v=0; v<42; ++v) selected[v]=&table[v][ids[v]];
            if (solver.solve(selected)) {
                std::cerr<<"Surviving distribution "<<x.key<<" ";
                for (int u : p) std::cerr<<u;
                std::cerr<<std::endl;
                std::exit(1);
            }
            t.nodes+=solver.nodes;
            t.branches+=solver.nodes>1;
            t.depth=std::max(t.depth,solver.max_depth);
        });
        assert(t.weighted==t.inputs);
        std::cout<<"anchor "<<x.key<<" "<<h<<" "<<x.stabilizer.size()<<" "<<t.inputs
                 <<" "<<t.classes<<" "<<t.labelled<<" "<<t.branches<<" "<<t.nodes
                 <<" "<<t.depth<<std::endl;
    }
}
} // namespace

int main(int argc, char** argv) {
    std::set<int> keep;
    for (int i=1; i<argc; ++i) {
        int k=std::atoi(argv[i]);
        assert(k>=1 && k<=2279 && !keep.count(k));
        keep.insert(k);
    }
    read_input();
    for (int h=0; h<4; ++h) {
        auto v=representatives(h);
        assert((int(v.size())==std::array<int,4>{345,844,966,124}[h]));
        check(h,v,keep);
    }
    assert(anchor_id==2279);
}
