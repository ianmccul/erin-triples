// True round 5,002s within a specified number of changes to a given calling.
// Input: identifier, tag, 834 P/B letters. No catalogue or omission lists.
// See letter-distance.md for the circular averaging argument.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>

namespace {
using namespace std;
using Row = uint16_t;
constexpr int n = 834;
constexpr int rows = 2520;
struct Arc {
    Row same, other;
    Row same_suffix, other_suffix;
};
alignas(64) Arc arcs[4][rows];
const Arc *steps[2*n];
Row before[4][rows];
Row tail, skipped[n];
int threshold[n+1], changed[n+1], distance_limit;
bool used[840];
uint64_t nodes, solutions;
string word, name;
set<string> answers;

string cross(string r, int p) {
    for (int i = 0; i < 7; ) {
        if (i == p-1) ++i;
        else {
            swap(r[i], r[i+1]);
            i += 2;
        }
    }
    return r;
}

void tables() {
    vector<string> odd;
    string r = "1234567";
    do {
        int v = 0;
        for (int i = 0; i < 7; ++i)
            for (int j = i+1; j < 7; ++j) v += r[i] > r[j];
        if (v%2) odd.push_back(r);
    } while (next_permutation(r.begin(), r.end()));
    assert(odd.size() == rows);
    // Consecutive triples of odd rows have the same last four places.
    sort(odd.begin(), odd.end(), [](const string &a, const string &b) {
        return a.substr(3)+a.substr(0,3) < b.substr(3)+b.substr(0,3);
    });
    map<string, Row> index;
    for (int i = 0; i < rows; ++i) {
        if (i) assert((odd[i].substr(3) == odd[i-1].substr(3)) == (i%3 != 0));
        index[odd[i]] = i;
    }
    for (int type = 0; type < 4; ++type) {
        bool seen[rows]{};
        for (int i = 0; i < rows; ++i) {
            auto t = odd[i];
            for (int p : {3,1,3}) t = cross(t, p);
            if (type < 2) t = cross(cross(t, 1), 3);
            Row s = index.at(cross(t, type%2 ? 5 : 7));
            Row a = index.at(cross(t, type%2 ? 7 : 5));
            arcs[type][i] = {s, a, Row(s/3), Row(a/3)};
            assert(!seen[a] && s != a);
            seen[a] = true;
            before[type][a] = i;
        }
    }
}

int kind(int i) { return 2*(i == 0) + (word[i] == 'B'); }

void report(int count) {
    assert(count > 0 && count <= distance_limit);
    string s = word;
    for (int i = 0; i < count; ++i) {
        char &letter = s[changed[i]%n];
        letter = (letter == 'B') ? 'P' : 'B';
    }
    ++solutions;
    if (answers.insert(s).second)
        cout << "found " << name << ' ' << count << ' ' << s << endl;
}

// Number the post-call rows from 0 at our chosen disagreement. Row 0
// and its predecessor at n-1 are already fixed. For each possible next
// disagreement walk up to it without changing a letter. Every recursive
// call takes a different letter. Stop at the first repeated suffix.
void search(const Arc *const *base, int start, Row current, int count) {
    ++nodes;
    int next = threshold[count];
    int j = start;
    while (true) {
        const Arc &a = base[j][current];
        if (j == n-1) {
            if (a.same == tail) report(count);
            if (j >= next && a.other == tail) {
                changed[count] = changed[0]+j;
                report(count+1);
            }
            break;
        }
        if (j >= next && !used[a.other_suffix]) {
            changed[count] = changed[0]+j;
            used[a.other_suffix] = true;
            search(base, j+1, a.other, count+1);
            used[a.other_suffix] = false;
        }
        if (used[a.same_suffix]) break;
        used[a.same_suffix] = true;
        skipped[j++] = a.same_suffix;
        current = a.same;
    }
    while (j > start) used[skipped[--j]] = false;
}

void run(int first, int stride, int end, bool detail) {
    nodes = solutions = 0;
    answers.clear();
    assert(word.size() == n && word.find_first_not_of("PB") == string::npos);
    for (int i = 0; i < n; ++i) steps[i+n] = steps[i] = arcs[kind(i)];
    for (int d = 1; d <= distance_limit; ++d)
        threshold[d] = (d*n + distance_limit-1)/distance_limit;
    clock_t start = clock();
    int roots = 0;
    for (int i = first; i < end; i += stride) {
        uint64_t last = nodes;
        ++roots;
        changed[0] = i;
        // Rotate the target, renaming its first odd row to row number 0.
        // The call into it is a disagreement, including for i = 0, when
        // only 3.1.3 precedes the call. The inverse fixes the final row.
        tail = before[kind(i)][0];
        if (tail/3 != 0) {
            used[0] = used[tail/3] = true;
            search(steps+i, 1, 0, 1);
            used[0] = used[tail/3] = false;
        }
        assert(none_of(begin(used), std::end(used), [](bool b){return b;}));
        if (detail) cout << "root " << name << ' ' << i << ' ' << nodes-last << endl;
    }
    cout << "result " << name << ' ' << distance_limit << ' ' << first << ' ' << stride
         << ' ' << roots << ' ' << nodes << ' ' << solutions << ' ' << answers.size()
         << ' ' << double(clock()-start)/CLOCKS_PER_SEC << endl;
}
} // namespace

int main(int argc, char **argv) {
    using namespace std;
    if (argc < 2 || argc > 6) {
        cerr << "usage: letter_distance limit [first [stride [end [detail]]]]\n";
        return 1;
    }
    distance_limit = stoi(argv[1]);
    int first = argc > 2 ? stoi(argv[2]) : 0;
    int stride = argc > 3 ? stoi(argv[3]) : 1;
    int end = argc > 4 ? stoi(argv[4]) : n;
    assert(distance_limit > 0 && distance_limit < n);
    assert(0 <= first && first < end && end <= n && stride > 0);
    tables();
    string tag;
    while (cin >> name >> tag >> word)
        run(first, stride, end, argc > 5);
    assert(cin.eof());
}
