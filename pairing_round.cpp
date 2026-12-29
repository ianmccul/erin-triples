// At 5,002 exclude the pre-call rows with a disallowed pairing
// whenever the indicated bell is in sixths. Try all the other rows.
// Use pairing_check.py for the input and to replay all the answers.
#define ERIN_HELD
#include "prefix_rows.cpp"

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int lo = argc>1 ? stoi(argv[1]) : 0;
    int hi = argc>2 ? stoi(argv[2]) : 184;
    branch = argc>3 ? stoi(argv[3]) : 300;
    assert(0<=lo && lo<hi && hi<=184 && branch>0);
    setup();
    make_patterns();
    aut.setup();

    // Each of 7 x 15 pairings occurs on 24 possible even rows.
    int cells[7][15][24], k, n;
    cin >> k >> n;
    assert(cin && k>=5 && k<=15 && n>0 && n<=5005);
    bool seen[N]{};
    for (auto& p:cells) for (auto& q:p) for (int& r:q) {
        cin >> r;
        assert(cin && 0<=r && r<N && !seen[r]);
        seen[r]=true;
    }
    vector<int> masks(n);
    for (int& m:masks) {
        cin >> m;
        assert(cin && 0<m && m<32768 && popcount(unsigned(m))==k);
    }
    for (int j=0;j<184;++j) {
        string omissions[6];
        for (auto& s:omissions) cin >> s;
        assert(cin);
        if (j<lo || j>=hi) continue;
        Problem p;
        p.build("",omissions);
        State starting;
        bool seeded=starting.seed(p);
        for (int b=0;b<7;++b) {
            nodes=hits=probes=0;
            int init=0;
            for (int t=0;t<n;++t) {
                if (!seeded) continue;
                State s=starting;
                bool okay=true;
                for (int h=32767^masks[t];h && okay;h&=h-1) {
                    for (int r:cells[b][countr_zero(unsigned(h))]) {
                        if (!s.add(r,false)) {
                            okay=false;
                            break;
                        }
                    }
                }
                if (okay) {
                    ++init;
                    walk(s,(7*j+b)*n+t);
                }
            }
            cout<<"end "<<j<<" "<<b<<" "<<n<<" "<<init<<" "
                <<nodes<<" "<<probes<<" "<<hits<<endl;
        }
    }
    cin>>ws;
    assert(cin.eof());
}
