// Permit arbitrary calls. Specify only which ordinary starts must occur.
// See held_starts.py. The short group stays in its normalized position.
#define ERIN_HELD
#include "prefix_rows.cpp"

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc>=3 && argc<=4);
    int low=stoi(argv[1]), high=stoi(argv[2]);
    assert(0<=low && low<high && high<=2520);
    branch=argc==4 ? stoi(argv[3]) : 1000;
    assert(branch>0);
    setup();
    make_patterns();
    aut.setup();
    int count;
    cin >> count;
    assert(0<count && count<=833);
    vector<int> required;
    for (int i=0; i<count; ++i) {
        string r;
        cin >> r;
        required.push_back(rows.at(r));
    }
    vector<vector<int>> placements;
    for (int j=low; j<high; ++j) {
        vector<int> image;
        for (int r:required) {
            string g=name[r];
            for (char& v:g) v=name[j][v-'1'];
            image.push_back(rows.at(g));
        }
        placements.push_back(image);
    }
    for (int j=0; j<184; ++j) {
        string omitted[6];
        for (auto& x:omitted) cin >> x;
        assert(cin);
        Problem p;
        p.build("",omitted);
        assert(p.nf==1 && p.given[0]==R);
        int tried=0;
        nodes=hits=probes=0;
        for (int k=low; k<high; ++k) {
            p.nf=1;
            bool clash=false;
            for (int r:placements[k-low]) {
                if (label[r]==label[R] || p.hole[label[r]]) {
                    clash=true;
                    break;
                }
                p.given[p.nf++]=r;
            }
            if (clash) continue;
            ++tried;
            State s;
            if (s.seed(p)) walk(s,2520*j+k);
        }
        cout<<"tested "<<j<<' '<<low<<' '<<high<<' '<<tried<<' '
            <<nodes<<' '<<probes<<' '<<hits<<endl;
    }
    cin >> ws;
    assert(cin.eof());
}
