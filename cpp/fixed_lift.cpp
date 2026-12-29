// Complete the projected fields of fixed_sections.cpp. At any
// intermediate level allow all genuine possibilities at the two fixed
// corners of each unassigned cube. Also check the full extent separately.
#define ERIN_EXTEND_FIXED
#include "fixed_sections.cpp"

namespace {
struct Level {
    Mask whole;
    Word width;
    Extended clean;
    vector<Extended> except;
    Word tests=0,kept=0,pass_clean=0;
    Level(Mask m,Word step) : whole(m),width(step) {
        clean.init(-1,whole);
        for (const auto& t:caps) {
            except.emplace_back();
            except.back().init(t.hole,whole);
        }
    }
    void activate(const Field& v) {
        for (int c=0;c<70;++c)
            active[c]=(whole>>c&1) ? &table[v[c]] : ext[c].get(v[c]);
    }
    Word pass(const Field& v,Word m);
};

Word ordinary_bit;
vector<Level> levels;
Word full_count,short_count,orbit_count,extensions,bottom_visits,allowed_count;
Word coarse_limit,deep_limit;
bool prefer_whole;
vector<bool> known_sections;
vector<int> nonstable;
Word skipped=0;

// With two or more fixed bells every normalizer image gives a
// second necessary projection. For this optimization use the list
// of ALL survivors from the first pass, across the whole class.
void read_known(const string& name) {
    for (int i=0;i<int(images.size());++i)
        if (find(stable.begin(),stable.end(),i)==stable.end()) nonstable.push_back(i);
    if (nonstable.empty() || name=="-") return;
    known_sections.resize(Word(1)<<(dim-offset));
    ifstream src(name);
    assert(src);
    Word x,m;
    while (src>>x>>m) {
        assert(x<known_sections.size() && m);
        for (int i:stable) {
            Word t=to_original(images[i].change,x<<offset)>>offset;
            assert(t>=x);
            known_sections[t]=true;
        }
    }
    assert(src.eof());
}

Word Level::pass(const Field& v,Word m) {
    ++tests;
    activate(v);
    limit_per_test=coarse_limit;
    if ((prefer_whole || (m&ordinary_bit)) && clean.accepts()) {
        ++pass_clean;
        ++kept;
        return m; // the relaxed search cannot rule out any placement
    }
    Word next=0;
    for (Word q=m&(ordinary_bit-1);q;q&=q-1) {
        int i=countr_zero(q);
        if (except[i].accepts()) next|=Word(1)<<i;
    }
    if (next) ++kept;
    return next;
}

void full(Word n,const Field& v) {
    State start;
    for (int c=0;c<70;++c) {
        assert(active[c]==&table[v[c]]);
        start[c]=active[c]->all;
    }
    State hit=start;
    if (!search(hit,Queue{all_cubes})) return;
    ++full_count;
    cout<<"full "<<label<<" "<<to_original(original,n);
    for (int c=0;c<70;++c) {
        const auto& src=*active[c];
        int k=first(hit[c]);
        cout<<" "<<src.encoding[k];
        for (int j=0;j<12;++j)
            reference[c][j]=int((src.parity>>j)&1)+((src.slot[j].small>>k&1)?0:2);
    }
    cout<<endl;
    exclude_reference=true;
    if (search(start,Queue{all_cubes})) {
        cout<<"another "<<label<<" "<<to_original(original,n);
        for (int c=0;c<70;++c)
            cout<<" "<<active[c]->encoding[first(start[c])];
        cout<<endl;
        exit(3);
    }
    exclude_reference=false;
}

void leaf(Word n,Word mask) {
    ++bottom_visits;
    Word distinct[128];
    int count=0;
    for (int i=0;i<int(images.size());++i) {
        Word u=to_original(images[i].change,n);
        if (u<n) return;
        if (find(distinct,distinct+count,u)==distinct+count) distinct[count++]=u;
    }
    ++orbit_count;
    extensions+=count;
    if (!known_sections.empty()) {
        for (int j=0;j<count;++j) if (!known_sections[distinct[j]>>offset]) {
            ++skipped;
            return;
        }
    }
    Field v=value(raw,n);
    Word allowed=levels.back().pass(v,mask);
    if (!allowed) return;
    ++allowed_count;
    if (allowed&ordinary_bit) full(n,v);

    Flags where;
    for (int i=0;i<int(edges.size());++i) if ((allowed>>which[i])&1) where.set(i);
    if (!where.any()) return;
    limit_per_test=deep_limit;
    Flags pass=filter(v,all_cubes,where);
    if (!pass.any()) return;
    int z=0;
    bool zero_failed=false;
    for (const auto& image:images) {
        Word u=to_original(image.change,n);
        if (find(distinct,distinct+z,u)!=distinct+z) continue;
        assert(distinct[z++]==u);
        Word t=to_original(original,u);
        for (int j=0;j<int(jobs.size());++j) if (pass.test(image.pairs[j])) {
            if (zero_failed) continue;
            auto& a=jobs[j];
            ++short_count;
            Word before=hits;
            trial(a.job,t,value(a.columns,t));
            if (!t && before==hits) zero_failed=true;
        }
    }
    assert(z==count);
}

void descend(Word n,Word mask,int depth) {
    if (depth+1==int(levels.size())) {
        leaf(n,mask);
        return;
    }
    auto& l=levels[depth];
    Word keep=l.pass(value(raw,n),mask);
    if (!keep) return;
    Word d=levels[depth+1].width;
    for (Word x=n;x<n+l.width;x+=d) descend(x,keep,depth+1);
}

void prepare_lift() {
    prepare_extended();
    assert(images.size()<=128);
    ordinary_bit=Word(1)<<caps.size();
    for (const auto& screen:screens) if (screen.batch_size<(Word(1)<<offset))
        levels.emplace_back(screen.visible,screen.batch_size);
    levels.emplace_back(all_cubes,1);
}

void run_one(Word x,Word check,Word first,Word end) {
    assert(x<(Word(1)<<(dim-offset)));
    Word n=x<<offset;
    for (int i:stable) assert(to_original(images[i].change,n)>=n);
    auto start=chrono::steady_clock::now();
    limit_per_test=4096;
    Word m=extended_test(n);
    assert(m && (!check || check==m));
    assert(first<end && end<=Word(1)<<offset);
    Word step=levels[0].width;
    assert(end==first+1 || (!(first%step) && !(end%step)));
    if (end==first+1 || !known_sections.empty()) {
        // At most 32768 completions in the classes using this path.
        // Visiting them directly is cheaper than the intermediate tests.
        for (Word i=n+first;i<n+end;++i) leaf(i,m);
    } else {
        for (Word i=n+first;i<n+end;i+=step) descend(i,m,0);
    }
    cout<<"result "<<label<<" "<<x<<" "<<m<<" "<<first<<" "<<end<<" "
        <<bottom_visits<<" "<<orbit_count<<" "<<extensions<<" "<<allowed_count<<" "
        <<short_count<<" "<<hits<<" "<<full_count<<" "<<proof_nodes<<" "<<nodes<<" "<<skipped<<" "
        <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    for (const auto& l:levels)
        cerr<<"stage "<<label<<" "<<x<<" "<<l.width<<" "<<l.tests<<" "<<l.kept
            <<" "<<l.pass_clean<<endl;
    skipped=full_count=short_count=orbit_count=extensions=bottom_visits=allowed_count=0;
    hits=proof_nodes=nodes=0;
    for (auto& l:levels) l.pass_clean=l.tests=l.kept=0;
}
} // namespace

int main(int argc,char**argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_input();
    prepare_lift();
    assert(argc>=3);
    if (string(argv[1])=="batch") {
        assert(argc==7);
        read_known(argv[2]);
        coarse_limit=stoull(argv[4]);
        deep_limit=stoull(argv[5]);
        prefer_whole=stoi(argv[6]);
        ifstream src(argv[3]);
        assert(src);
        Word x,m,a,b;
        while (src>>x>>m>>a>>b) run_one(x,m,a,b);
        assert(src.eof());
        return 0;
    }
    coarse_limit=argc>=4?stoull(argv[3]):256;
    deep_limit=argc>=5?stoull(argv[4]):512;
    prefer_whole=argc>=6?stoi(argv[5]):0;
    Word a=argc>=7?stoull(argv[6]):0;
    Word b=argc>=8?stoull(argv[7]):Word(1)<<offset;
    run_one(stoull(argv[1]),stoull(argv[2]),a,b);
}
