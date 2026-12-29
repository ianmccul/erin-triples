// Split one affine family of parities into intervals of Gray-code indices.
// Concatenate X.geom (or M.geom) and the one numbered .in file as input.
#define ERIN_PAIRED
#define ERIN_UNION
#include "near_actions.cpp"
int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    geometry();
    int i,d;
    cin>>i>>d;
    assert(cin && d>0 && d<50 && argc>=3);
    Word lo=stoull(argv[1]),hi=stoull(argv[2]);
    assert(hi>lo && hi<=Word(1)<<d);
    Field v=get_field();
    vector<Field> basis(d);
    for (auto& w:basis) w=get_field();
    string end;
    assert(!(cin>>end) && cin.eof());
    auto toggle=[&](int j) {
        for (int c=0;c<cubes;++c) v[c]^=basis[j][c];
    };
    for (Word k=lo^(lo>>1);k;k&=k-1) toggle(countr_zero(k));
    auto start=chrono::steady_clock::now();
    for (Word k=lo;k<hi;++k) {
        if (k>lo) toggle(countr_zero(k));
        trial(i,k^(k>>1),v);
    }
    Word n=hi-lo;
    cout<<"done 110 "<<lo<<" "<<hi<<" "<<n<<" "<<n<<" "<<n<<" "<<n<<" "<<hits<<" 0 "
        <<nodes<<" "<<n<<" 0 "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
