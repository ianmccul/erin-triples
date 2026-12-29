// What can lie between two identical intervals 420 calls apart?
// Enumerate the short intervals at either side, with an optional gap.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

namespace {
constexpr int Max=80, R=2520, S=840;
string names[R], suffix[S];
int arc[R][3], pred[R][3], sf[R], action[R], inverse_action[R];
struct Vertex { int orbit, bit; };
Vertex vertex[S];
int order[R], square[R], m[S];
int left_start, right_start, bound, lower, gap;
int tally[S][2];
string shift;
using Bits=uint8_t;
int state[S], type[S];
int score[3][64], inc[3][64][6];

int parity(const string& w) {
    int p=0;
    for (int i=0;i<7;i++) for (int j=0;j<i;j++) p^=w[j]>w[i];
    return p;
}

string put(const string& r,const string& p) {
    string t;
    for (char c:p) t+=r[c-'1'];
    return t;
}
int ordinal(const string& g) {
    string a=g;
    int n=1;
    while (a!=names[0]) {a=put(g,a); ++n;}
    return n;
}
int code(const string& s) {
    int v=0;
    for (char c:s) v=7*v+(c-'1');
    return v;
}

int direct[823543];
void init() {
    string r="1234567";
    int i=0;
    map<string,int> num;
    do {
        if (parity(r)) continue;
        direct[code(r)]=i;
        sf[i]=num.try_emplace(r.substr(3),int(num.size())).first->second;
        suffix[sf[i]]=r.substr(3);
        names[i++]=r;
    } while (next_permutation(r.begin(),r.end()));
    assert(i==R && num.size()==S);
    for (i=0;i<R;i++) {
        order[i]=ordinal(names[i]);
        int b=0;
        for (auto v:{"3152746","3152467","3152674"}) {
            auto t=put(names[i],v);
            int j=direct[code(t)];
            assert(names[j]==t);
            arc[i][b]=j;
            pred[j][b]=i;
            ++b;
        }
    }
    // A selected suffix from one of the two short intervals marks a bit.
    // Each odd gap in the cycle between marks needs another deletion.
    for (int c=0;c<3;c++) {
        int size=2*c+2;
        for (int u=1;u<(1<<size);u++) {
            int holes=0;
            for (int j=0;j<size;j++) if (u>>j&1) {
                int d=0;
                while (!(u>>((j+1+d)%size)&1)) ++d;
                holes+=d%2;
            }
            score[c][u]=holes;
            for (int j=0;j<size;j++) if (u>>j&1) {
                int v=u^(1<<j);
                inc[c][v][j]=holes-score[c][v];
                assert(abs(inc[c][v][j])==1);
            }
        }
    }
}

bool flip(const string& q,char a,char b) {
    auto slot=[&](char x){size_t i=q.find(x); return i==string::npos ? 0 : 4+int(i);};
    int i=slot(a), j=slot(b);
    if (i>j) swap(i,j);
    return (i==0&&j==5)||(i==4&&j==5)||(i==4&&j==7)||(i==5&&j==7);
}
void prepare(int z) {
    shift=names[z];
    for (int i=0;i<R;i++) {
        int a=direct[code(put(shift,names[i]))];
        action[i]=a;
        inverse_action[a]=i;
        m[sf[i]]=sf[a];
    }
    for (int i=0;i<R;i++) square[i]=action[action[i]];
    for (auto &v:vertex) v.orbit=-1;
    int count=0;
    for (int i=0;i<S;i++) if (vertex[i].orbit<0) {
        int u=i,k=0;
        do {
            vertex[u]={count,k++};
            u=m[u];
        } while (u!=i);
        assert(k%2==0 && k<=6);
        type[count++]=k/2-1;
    }
    int cols=0;
    for (char a='1';a<='7';a++) {
        string t;
        char b=a;
        do {t+=b; b=shift[b-'1'];} while (b!=a);
        int d=t.size()/2;
        if (t.size()%2 || t[0]!=*min_element(t.begin(),t.end())) continue;
        assert(cols<2);
        int num=0;
        for (int i=0;i<S;i++) {
            int s=0;
            for (int j=0;j<d;j++) s+=flip(suffix[i],t[j],t[j+d]);
            tally[i][cols]=s;
            num+=s;
        }
        assert(num==240*d);
        ++cols;
    }
    assert(cols==2);
    left_start=0;
    right_start=inverse_action[0];
    assert(sf[left_start]!=sf[right_start]);
}

struct Statistics { int64_t first=0, nodes=0, ends=0, paired=0, accepted=0; };
Statistics stats[Max+1];
int first_word[Max],second_word[Max];
int t, end_first, end_second, short_first, short_second;
bool occupied(int s) {
    auto [u,j]=vertex[s];
    return state[u]>>j&1;
}

// Marking two more consecutive suffixes tests whether they may be the
// heads of the long intervals, or their last starts.
int change(int s) {
    auto [u,j]=vertex[s];
    auto &v=state[u];
    assert(!(v>>j&1));
    int val=inc[type[u]][v][j];
    v|=1<<j;
    return val;
}
void undo(int s) {
    auto [u,j]=vertex[s];
    state[u]^=1<<j;
}
bool join(int holes) {
    assert(holes==0);
    auto a=sf[end_first], b=sf[end_second];
    if (occupied(a)||occupied(b)) return false;
    holes+=change(a);
    holes+=change(b);
    bool ok=false;
    if (!holes) for (int call=0;call<2;call++) {
        int v=sf[pred[short_second][call]], w=m[v];
        if (occupied(v)||occupied(w)) continue;
        int h=change(v);
        h+=change(w);
        undo(w);
        undo(v);
        if (h==0) {ok=true;break;}
    }
    undo(b);
    undo(a);
    return ok;
}

void output() {
    ++stats[t].accepted;
    // Display the normalisation with F in the first word when present.
    string a,b;
    for (int i=0;i<t;i++) {
        a+="PBF"[first_word[i]];
        b+="PBF"[second_word[i]];
    }
    if (gap) {
        // Exchange halves. Starting at the old right head, relabel by
        // shift to make it rounds. The new shift is the old inverse.
        cout<<order[right_start]<<" "<<names[right_start]<<" "<<b<<" "<<a<<" "
            <<names[action[end_second]]<<" "<<names[end_first]<<"\n";
    } else {
        cout<<order[right_start]<<" "<<shift<<" "<<a<<" "<<b<<" "
            <<names[end_first]<<" "<<names[action[end_second]]<<"\n";
    }
}

void second(int k,int r,int holes,int f,int d0,int d1) {
    ++stats[t].nodes;
    int s=sf[r];
    if (s==sf[end_first] || s==sf[end_second]) return;
    auto [u,j]=vertex[s];
    auto &v=state[u];
    if (v>>j&1) return;
    holes+=inc[type[u]][v][j];
    if (holes>t-k-1) return;
    v|=1<<j;
    d0-=tally[s][0];
    d1-=tally[s][1];
    if (k==t-1) {
        int next=arc[r][0]==end_second?0:arc[r][1]==end_second?1:arc[r][2]==end_second?2:-1;
        if (next>=0 && next!=first_word[k] && (next==2)==bool(f)
            && (t>1 || next!=first_word[0])) {
            ++stats[t].ends;
            if ((d0&3)==2 && (d1&3)==2) {
                ++stats[t].paired;
                second_word[k]=next;
                if (join(holes)) output();
            }
        }
    } else {
        for (int c=0;c<2+f;c++) {
            if (!k && c==first_word[0]) continue;
            second_word[k]=c;
            second(k+1,arc[r][c],holes,f-(c==2),d0,d1);
        }
    }
    v^=1<<j;
}

void first(int k,int r,int holes,int d0,int d1) {
    int s=sf[r];
    if (s==sf[right_start]) return;
    auto [u,j]=vertex[s];
    auto &v=state[u];
    if (v>>j&1) return;
    if (k>=lower && !occupied(m[s]) && m[s]!=sf[right_start]) {
        ++stats[k].first;
        t=k;
        short_first=left_start;
        short_second=right_start;
        end_first=r;
        end_second=action[r];
        second(0,short_second,holes,gap,d0,d1);
    }
    if (k==bound) return;
    holes+=inc[type[u]][v][j];
    v|=1<<j;
    d0+=tally[s][0];
    d1+=tally[s][1];
    // In a round block choose the half that starts its short word plain.
    for (int c=0;c<2;c++) {
        if (!gap && !k && c) continue;
        first_word[k]=c;
        first(k+1,arc[r][c],holes,d0,d1);
    }
    v^=1<<j;
}

} // namespace

int main(int argc,char**argv) {
    assert(argc==6);
    init();
    lower=stoi(argv[1]);bound=stoi(argv[2]);gap=stoi(argv[3]);
    int first_case=stoi(argv[4]),last_case=stoi(argv[5]);
    assert(1<=lower && lower<=bound && bound<60 && (gap==0||gap==1));
    assert(0<=first_case && first_case<last_case && last_case<=945);
    int id=0;
    auto start=chrono::steady_clock::now();
    for (int z=1;z<R;z++) if (order[z]%2==0) {
        if (id>=first_case && id<last_case) {
            prepare(z);
            first(0,0,0,0,0);
            for (int v:state) assert(!v);
        }
        id++;
        if (id%100==0) cerr<<"progress "<<id<<" "
             <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
    assert(id==945);
    for (int k=lower;k<=bound;k++) {
        auto &s=stats[k];
        cout<<"checked "<<gap<<" "<<first_case<<" "<<last_case<<" "<<k<<" "
            <<s.first<<" "<<s.nodes<<" "<<s.ends<<" "<<s.paired<<" "<<s.accepted<<"\n";
    }
}
