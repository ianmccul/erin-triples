// Project onto one fixed bell. Include also the two known corners
// on every other cube, so that all 480 known links can be used.
// This test supports the classes with a fixed bell in positions 1.
#define ERIN_OTHER_SECTIONS
#include "five_sections.cpp"
#include <fstream>

namespace {
struct Corners {
    int index;
    Domain domains[4][4];
    int loc(unsigned p,int row) {
        int v=(p>>(3*row))&7;
        assert(popcount((unsigned)v)%2==1);
        return v>>1;
    }
    const Domain* get(int id) {
        unsigned p=table[id].parity;
        return &domains[loc(p,index)][loc(p,index+4)];
    }
    void fill(int c) {
        int u=0;
        for(int i=0;i<24;++i) if(links[c][i].cube<30) u|=1<<i;
        int x=countr_zero((unsigned)u)/3;
        assert(u==((7+7*4096)<<(3*x)) && x<4);
        index=x;
        // One incoming and one outgoing corner are visible. Their
        // three incident edges are disjoint, since there is no loop.
        for(int k=0;k<729;++k) {
            unsigned p=0;
            int pat[24]{};
            int z=k;
            for(int i:{x,x+4})for(int j=0;j<3;++j){
                int t=3*i+z%3;z/=3;
                pat[t]|=1<<j;p^=1u<<t;
            }
            add_choice(domains[loc(p,x)][loc(p,x+4)],k,pat,p);
        }
    }
};
Corners ext[70];
struct Extended {
    Mask used;
    Mask send[70]{};
    int open[70]{};
    int hole;
    void init(int c0,Mask whole=visible) {
        hole=c0;
        used=c0==-1 ? all_cubes:all_cubes^(Mask(1)<<c0);
        for(int c=0;c<70;++c) {
            Mask z=0;
            for(int i=0;i<24;++i) if((neighbor[c][i]&used) && c!=hole && (c<30 || links[c][i].cube<30 || ((whole>>c & 1) && (neighbor[c][i]&whole)))) {
                z|=(Mask(1)<<i)|(Mask(1)<<(24+i))|(Mask(7)<<(48+3*i));
            }
            for (const auto& e:edges) for (const Site& u:e.edges) if (u.missing==c0) {
                int id=36*u.cube+u.pos;
                for(int k=0;k<72;++k) if (partner[c][k]==id) {
                    z&=~(Mask(1)<<(48+k));
                }
            }
            send[c]=z;
            open[c]=unsigned(z)&4095;
        }
    }
    // All links touching a complete cube are visible. At other
    // links neither exclusion nor branching can be used.
    bool possible(State& state,Queue q) const {
        if (++proof_nodes>stop) return true;
        while (q.waiting) {
            int c=q.pop();
            Mask common=exclusions(*active[c],state[c]) & send[c];
            Mask fresh=common & ~state.sent[c];
            state.sent[c]=common;
            for (;fresh;fresh&=fresh-1) {
                int k=first(fresh);
                int i=k<48 ? k%24 : (k-48)/3;
                const auto& e=links[c][i];
                const auto& b=active[e.cube]->slot[e.slot];
                Mask cut=k<24 ? b.small : k<48 ? ~b.small :
                         b.singleton[e.forbidden[(k-48)%3]];
                Mask& y=state[e.cube];
                if (y&cut) {
                    y&=~cut;
                    if (!y) return false;
                    q.add(e.cube);
                }
            }
        }
        int best=129,pick=-1;
        Mask split=0;
        for(int c=0;c<70;++c){
            if (c==hole) continue;
            int n=size(state[c]);
            if(n<=1||n>=best) continue;
            unsigned pending=open[c]&unsigned(~(state.sent[c]|(state.sent[c]>>24)));
            if(!pending) continue;
            best=n;pick=c;
            split=state[c]&active[c]->slot[countr_zero(pending)].small;
        }
        if(pick<0) return true;
        assert(split&&split!=state[pick]);
        State next=state;
        next[pick]=split;
        Queue k{Mask(1)<<pick};
        if(possible(next,k))return true;
        state[pick]^=split;
        return possible(state,k);
    }
    bool accepts(){
        State a{};
        for(int c=0;c<70;++c)a[c]=active[c]->all;
        stop=proof_nodes+limit_per_test;
        return possible(a, Queue{used});
    }
};
vector<Extended> caps;

Extended entire;
int offset;
vector<int> which;
Word simple,ordinary;

void prepare_extended() {
    assert(!screens.empty() && (screens[0].visible&visible)==visible);
    offset=countr_zero(screens[0].batch_size);
    assert(dim-offset<=30 && dim-offset>0);
    for (int c=30;c<70;++c) {
        auto& a=ext[c];
        a.fill(c);
        // The two specified corners do not depend on any hidden bit.
        for(int j=1;j<=offset;++j)
            assert(a.get(raw[0][c])==a.get(raw[0][c]^raw[j][c]));
    }
    Mask seen=0;
    for (const auto& e:edges) if (!(seen&e.sites)) {
        if (e.sites&visible) {
            assert(!(e.sites&~visible));
            sections.emplace_back();
            sections.back().prepare(first(e.sites));
        }
        caps.emplace_back();
        caps.back().init(first(e.sites));
        seen|=e.sites;
    }
    assert(seen==all_cubes && caps.size()<63);
    for (const auto& e:edges) {
        // For the preliminary section an outside hole is harmless.
        // For the extended one always use the orbit of the true hole.
        bool ok=false;
        int index=-1;
        for (Site s:e.edges) {
            for (const auto& t:sections) ok|=t.covers(s);
            for (int j=0;j<int(caps.size());++j) if (caps[j].hole==s.missing) {
                assert(index<0 || index==j);
                index=j;
            }
        }
        assert(ok && index>=0);
        which.push_back(index);
    }
    entire.init(-1);
    for (int i=0;i<int(images.size());++i) {
        bool ok=true;
        for (int j=0;j<offset;++j) if (images[i].change[j]>>offset) ok=false;
        if (ok) stable.push_back(i);
    }
    assert(!stable.empty() && stable[0]==0 && images.size()%stable.size()==0);
}

Word extended_test(Word n) {
    if (!test(n)) return 0;
    ++simple;
    auto v=value(raw,n);
    for (int c=30;c<70;++c) active[c]=ext[c].get(v[c]);
    Word m=0;
    for (int i=0;i<int(caps.size());++i) if (caps[i].accepts()) m|=Word(1)<<i;
    if (m && entire.accepts()) {
        ++ordinary;
        m|=Word(1)<<caps.size();
    }
    return m;
}

void first_scan(Word a,Word b) {
    assert(a<b && b<=Word(1)<<(dim-offset));
    Word orbit[128];
    assert(stable.size()<=128);
    auto start=chrono::steady_clock::now();
    for (Word k=a;k<b;++k) {
        Word x=k^(k>>1);
        int n=0;
        for (int i:stable) {
            Word y=to_original(images[i].change,x<<offset)>>offset;
            if (y<x) {n=0;break;}
            if (find(orbit,orbit+n,y)==orbit+n) orbit[n++]=y;
        }
        if (!n) continue;
        assert(stable.size()%n==0);
        units+=n;
        ++reps;
        if (Word m=extended_test(x<<offset)) {
            ++witnesses;
            cout<<"keep "<<label<<" "<<x<<" "<<m<<'\n';
        }
    }
    cout<<"end "<<label<<" "<<a<<" "<<b<<" "<<stable.size()<<" "<<caps.size()<<" "
        <<reps<<" "<<units<<" "<<simple<<" "<<witnesses<<" "<<ordinary<<" "
        <<proof_nodes<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
} // namespace

#ifndef ERIN_EXTEND_FIXED
int main(int argc,char**argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    read_input();
    prepare_extended();
    assert(argc==4);
    limit_per_test=stoull(argv[3]);
    first_scan(stoull(argv[1]),stoull(argv[2]));
}
#endif
