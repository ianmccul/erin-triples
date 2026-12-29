// Add three reference fields modulo 2 and test every labelling at 5,002.
// The same triple supplies a candidate for a full cover at 5,040.
#define ERIN_TRIPLE
#include "paired_actions.cpp"
#include <fstream>
#include <map>
#include <set>
#include <tuple>
#include <unordered_map>

namespace {
constexpr int order=5040;
struct Triple {uint16_t a,b,c,weight;};
static_assert(sizeof(Triple)==8);
vector<int> kind;
vector<Field> sample;
vector<array<uint16_t,order>> renamed;
vector<vector<int>> move_to_min;
Field delta;
array<Site,order> site;
array<vector<int>,cubes> at;
map<Field,int> reference_id;
int count_patterns;
Word trivial, full_hits, positions, whole_nodes, complete_proofs;
Word tag(int a,int b,int c) {
    return (Word(a)*count_patterns+b)*count_patterns+c;
}

Field sum3(int a,int b,int c) {
    Field v;
    for (int j=0;j<cubes;++j) v[j]=sample[a][j]^sample[b][j]^sample[c][j];
    return v;
}

void read_sample() {
    geometry();
    set_links();
    cin>>count_patterns;
    assert(0<count_patterns && count_patterns<65536);
    int n=count_patterns;
    kind.resize(n);renamed.resize(n);move_to_min.resize(n);
    for (int i=0;i<n;++i) {
        cin>>kind[i];
        sample.push_back(get_field());
        assert(reference_id.emplace(sample.back(),i).second);
        renamed[i][0]=i;
        assert(i==0 || kind[i-1]<=kind[i]);
    }
    delta=get_field();
    int next[6][order];
    vector<int> moves[6];
    for (int k=0;k<6;++k) {
        for (int& x:next[k]) cin>>x;
        moves[k].resize(n);
        for (int& x:moves[k]) cin>>x;
        for (int i=0;i<n;++i)
            assert(moves[k].at(moves[k][i])==i && kind[moves[k][i]]==kind[i]);
    }
    for (int g=0;g<order;++g) {
        auto& [x,c,i]=site[g];
        cin>>x>>c>>i;
        assert(cin && x>=0 && x<cubes && c>=0 && c<cubes && i>=0 && i<36);
        at[x].push_back(g);
    }
    for (auto& v:at) assert(v.size()==order/cubes);
    bool seen[order]={true};
    vector<int> q{0};
    for (int j=0;j<int(q.size());++j) {
        int g=q[j];
        for (int k=0;k<6;++k) {
            int h=next[k][g];
            assert(h>=0 && h<order);
            for (int i=0;i<n;++i) {
                int x=moves[k][renamed[i][g]];
                if (seen[h]) assert(renamed[i][h]==x);
                else renamed[i][h]=x;
            }
            if (!seen[h]) {seen[h]=true;q.push_back(h);}
        }
    }
    assert(q.size()==order);
    int lo=0;
    for (int i=0;i<n;++i) {
        if (kind[i]!=kind[lo]) lo=i;
        for (int g=0;g<order;++g)
            if (renamed[i][g]==lo) move_to_min[i].push_back(g);
        assert(!move_to_min[i].empty());
    }
}

void enumerate(const string& name) {
    ofstream out(name,ios::binary);
    assert(out);
    int n=count_patterns;
    Word checks=0,number=0,at_zero=0,at_last=0;
    for (int a=0;a<n;++a) {
        if (a && kind[a-1]==kind[a]) continue;
        for (int b=a+1;b<n;++b) {
            bool good=true;
            for (int h:move_to_min[a]) if (renamed[b][h]<b) {
                good=false;break;
            }
            if (!good) continue;
            for (int c=b+1;c<n;++c) {
                int same=0;
                auto accept=[&](int x,int y,int z) {
                    for (int h:move_to_min[x]) {
                        int u=renamed[y][h],v=renamed[z][h];
                        if (u>v) swap(u,v);
                        if (u<b || (u==b && v<c)) return false;
                        same+=u==b && v==c;
                    }
                    return true;
                };
                if (!accept(a,b,c)) continue;
                if (kind[a]==kind[b] && !accept(b,a,c)) continue;
                if (kind[a]==kind[c] && !accept(c,a,b)) continue;
                assert(same && !(order%same));
                int weight=order/same;
                ++number;
                checks+=weight;
                at_zero+=!a;
                at_last+=kind[c]==61;
                Triple t{uint16_t(a),uint16_t(b),uint16_t(c),uint16_t(weight)};
                out.write(reinterpret_cast<const char*>(&t),sizeof(t));
            }
        }
    }
    out.close();
    assert(out && checks==Word(n)*(n-1)*(n-2)/6);
    cout<<"grouped "<<n<<" "<<number<<" "<<checks<<" "<<at_zero<<" "<<at_last<<endl;
}

bool exact_full(const Field& v,Word id) {
    State d;
    for (int c=0;c<cubes;++c) d[c]=active[c]->all;
    auto start=nodes;
    bool answer=search(d,Queue{all_cubes});
    whole_nodes+=nodes-start;
    if (answer) {
        ++full_hits;
        cout<<"full "<<id;
        for (int c=0;c<cubes;++c) {
            assert(v[c]>=0 && active[c]==&table[v[c]]);
            int k=first(d[c]);
            cout<<" "<<active[c]->encoding[k];
            for (int i=0;i<12;++i)
                reference[c][i]=int((active[c]->parity>>i)&1)
                            + ((active[c]->slot[i].small>>k&1) ? 0 : 2);
        }
        cout<<endl;
        State again;
        for (int c=0;c<cubes;++c) again[c]=active[c]->all;
        exclude_reference=true;
        assert(!search(again,Queue{all_cubes}));
        exclude_reference=false;
    }
    return answer;
}

void test(Triple t, int force=0) {
    Word id=tag(t.a,t.b,t.c);
    Field v=sum3(t.a,t.b,t.c);
    // These fields are checked separately, once for each input pattern.
    if (!force && reference_id.count(v)) {
        ++trivial;
        return;
    }
    Trace initial;
    for (int j=0;j<cubes;++j) {
        active[j]=&table[v[j]];
        initial.domains[j]=active[j]->all;
    }
    array<bool,order> viable;
    viable.fill(true);
    Mask remaining=all_cubes;
    auto test_site=[&](Site missing) {
        ++attempts;
        Trace state=initial;
        Mask used=all_cubes;
        omit=missing;
        if (missing.missing>=0) {
            used^=Mask(1)<<missing.missing;
            state.domains[missing.missing]=0;
        }
        fill_n(used_edge,cubes,0);
        stop=proof_nodes+limit_per_test;
        Mask proof=fail(state,Queue{used},used);
        if (!proof) return false;
        assert(!(proof&~used));
        // Keep a position only if changing a cube or allowing the
        // exceptional pair might invalidate this proof.
        for (Mask x=remaining&~proof;x;x&=x-1) {
            int j=first(x);
            bool still=false;
            for (int g:at[j]) {
                if (!viable[g]) continue;
                if (used_edge[site[g].cube]>>site[g].pos & 1) still=true;
                else viable[g]=false;
            }
            if (!still) remaining^=Mask(1)<<j;
        }
        return true;
    };
    if (!test_site({-1,-1,-1})) exact_full(v,id);
    else ++complete_proofs;

    // For the same missing cube, first ignore no singleton and then
    // the specific one, if any remaining image needs a further test.
    for (int j=0;j<cubes;++j) {
        if (!(remaining>>j&1)) continue;
        if (test_site({j,-1,-1})) {
            for (int g:at[j]) if (viable[g]) {
                bool failed=test_site(site[g]);
                assert(!failed || !viable[g]);
            }
        }
    }
    set<Field> tested_here;
    for (Mask x=remaining;x;x&=x-1) {
        for (int g:at[first(x)]) if (viable[g]) {
            auto result=sum3(renamed[t.a][g],renamed[t.b][g],renamed[t.c][g]);
            for (int i=0;i<cubes;++i) result[i]^=delta[i];
            if (!tested_here.insert(result).second) continue;
            ++positions;
            trial(g,id,result);
        }
    }
}
} // namespace

int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc>2);
    read_sample();
    string cmd=argv[1];
    if (cmd=="list") {enumerate(argv[2]);return 0;}
    auto start=chrono::steady_clock::now();
    Word done=0, weight=0;
    limit_per_test=512;
    if (cmd=="test") {
        assert(argc>=5);
        Word lo=stoull(argv[3]),hi=stoull(argv[4]);
        ifstream f(argv[2],ios::binary);
        assert(f && lo<hi);
        f.seekg(lo*sizeof(Triple));
        for (Word k=lo;k<hi;++k) {
            Triple t;
            f.read(reinterpret_cast<char*>(&t),sizeof(t));
            assert(f && t.a<t.b && t.b<t.c && t.c<count_patterns);
            ++done;
            weight+=t.weight;
            test(t);
        }
    } else if (cmd=="single") {
        assert(argc==5);
        test(Triple{uint16_t(stoi(argv[2])),uint16_t(stoi(argv[3])),uint16_t(stoi(argv[4])),1},1);
        ++done;
    } else if (cmd=="base") {
        // A + 0 + 0 over the binary field is A.
        for (int a=0;a<count_patterns;++a) if (!a || kind[a-1]!=kind[a]) {
            test(Triple{0,0,uint16_t(a),1},1);
            ++done;
        }
    } else {assert(false);}
    cout<<"summary "<<done<<" "<<weight<<" "<<trivial<<" "<<complete_proofs<<" "<<positions<<" "<<hits
        <<" "<<full_hits<<" "<<attempts<<" "<<proof_nodes<<" "<<nodes<<" "<<whole_nodes<<" "
        <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
