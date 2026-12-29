// Prove that a set of prescribed pre-call rows forces a single table.
// The choice of rows is made and checked separately in forty_fronts.py.
// The input uses the same local subsets as twenty_rule.cpp.
#define ERIN_GIVEN
#include "twenty_rule.cpp"

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    load();
    fill(val,val+N,-1);
    int n;
    cin >> n;
    assert(cin && 0<n && n<=N);
    for (int i=0; i<n; i++) {
        int x;
        cin >> x;
        assert(cin && 0<=x && x<N);
        if (!fix(x,1)) {
            cerr << "The prescribed rows contradict one another.\n";
            return 1;
        }
    }
    cin >> ws;
    assert(cin.eof());
    int forced = size_;
    nodes = calls = props = depth = 0;
    if (outside(0))
        return 2;
    cout << "verified " << n << " " << forced << " " << nodes << " "
         << calls << " " << depth << endl;
}
