// Traverse whole subspaces between successive sections of paired_actions.
// The input uses paired_actions.py --one-bell. A range boundary lies
// between two complete restrictions to the first section.
#define ERIN_TRIPLE
#include "paired_actions.cpp"

namespace {
struct Prefix {
    Word high;
    int image;
};
vector<Prefix> selected;
vector<int> stable;

// Choose one image for each distinct transformed restriction. This is
// sufficient even if more than one transformation gives that restriction.
// Each selected image is a bijection from all completions of the current
// prefix onto all completions of that transformed prefix.
bool choose_images(Word prefix, Word width) {
    selected.clear();
    for (int i:stable) {
        Word a=to_original(images[i].change,prefix) & -width;
        if (a<prefix) return false;
        if (none_of(selected.begin(),selected.end(),[&](Prefix t){return t.high==a;}))
            selected.push_back({a,i});
    }
    assert(selected.front().high==prefix && selected.front().image==0);
    return true;
}

// Test just the combinations surviving all necessary tests. For every
// exact search convert back to the coordinates of the original problem.
void finish(Word x, const Flags& pass) {
    for (Prefix p:selected) {
        const auto& m=images[p.image];
        Word u=to_original(m.change,x);
        assert((u & -screens[0].batch_size)==p.high);
        Word t=to_original(original,u);
        for (int j=0;j<int(jobs.size());++j) if (pass.test(m.pairs[j])) {
            Work& a=jobs[j];
            ++a.passed;
            trial(a.job,t,value(a.columns,t));
        }
    }
}

Word levels[50]{}, leaves_tested;
void refine(Word x, int depth, const Flags& allowed) {
    assert(depth<=int(screens.size()));
    Word width=depth==int(screens.size()) ? 1 : screens[depth].batch_size;
    assert(!(x & (width-1)));
    Mask active_set=(width==1) ? all_cubes : screens[depth].visible;
    ++levels[depth];
    Flags pass=filter(value(raw,x),active_set,allowed);
    if (pass.none()) return;
    if (width==1) {
        ++leaves_tested;
        finish(x,pass);
        return;
    }
    Word step=depth+1==int(screens.size()) ? 1 : screens[depth+1].batch_size;
    assert(step<width && !(width%step));
    for (Word y=x; y<x+width; y+=step) refine(y,depth+1,pass);
}

void scan_prefixes(Word low, Word high) {
    auto start=chrono::steady_clock::now();
    assert(screens.size()>0);
    Word width=screens[0].batch_size;
    assert(low<high && high<=Word(1)<<dim && !(low%width) && !(high%width));
    // The stabilizer of the kernel is a subgroup of the normalizer.
    // It acts on the high bits because low bits have zero high image.
    for (int i=0;i<int(images.size());++i) {
        bool ok=true;
        for (int j=0;j<countr_zero(width);++j)
            if (images[i].change[j] >= width) ok=false;
        if (ok) stable.push_back(i);
    }
    assert(!stable.empty() && !stable.front() && images.size()%stable.size()==0);
    Flags allowed;
    for (Word i=low;i<high;i+=width) {
        Word x=(i^(i>>1)) & -width;
        if (!choose_images(x,width)) continue;
        assert(stable.size()%selected.size()==0);
        reps+=width;
        actual+=width*selected.size();
        allowed.reset();
        for (Prefix p:selected)
            for (int k:images[p.image].pairs) allowed.set(k);
        refine(x,0,allowed);
    }
    for (const auto& a:jobs) remaining+=a.passed;
    cerr<<"levels "<<label<<" "<<low<<" "<<stable.size();
    for (int i=0;i<=int(screens.size());++i) cerr<<" "<<levels[i];
    cerr<<" "<<leaves_tested<<endl;
    cout<<"done "<<label<<" "<<low<<" "<<high<<" "<<reps<<" "<<actual<<" "
        <<jobs.size()*actual<<" "<<remaining<<" "<<hits<<" "<<proof_nodes<<" "<<nodes<<" "<<attempts<<" "
        <<immediate<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
} // namespace

int main(int argc,char**argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_input();
    assert(argc==4);
    limit_per_test=stoull(argv[3]);
    scan_prefixes(stoull(argv[1]),stoull(argv[2]));
}
