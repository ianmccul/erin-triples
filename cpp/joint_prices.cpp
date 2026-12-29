// Numerical helper for combined_path.py. The Python program independently
// checks the returned prices using exact integer inequalities.
// Input native binary int64 arrays. Run vertices are (start, length).
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>
using namespace std;

constexpr int N = 840, V = 2520 * 7;
struct Edge {
    int x, y, inner[3];
    double charge, step, weight;
};
int slot[V][7];
double cost[N], rate[N], direction[N], p[N], lookp[N];
double flow[V], speed[V], balance[V], potential[V], lookv[V];
double first[V], second[V], whole[V], usage[V];
vector<Edge> edges;

vector<int64_t> read(int count) {
    vector<int64_t> values(count);
    cin.read(reinterpret_cast<char *>(values.data()), count * sizeof(int64_t));
    assert(cin);
    return values;
}

int iterations, steps;
double scale, lower, limit;
void init() {
    auto h = read(6);
    int m = h[0];
    iterations = h[1];
    scale = h[2];
    lower = h[3] / scale;
    limit = h[4] / scale;
    steps = h[5];
    assert(m > 0 && iterations > 0 && steps > 0 && scale > 0);
    auto table = read(V * 7);
    for (int i = 0; i < V; ++i)
        for (int j = 0; j <= i % 7; ++j) {
            slot[i][j] = table[i * 7 + j];
            assert(0 <= slot[i][j] && slot[i][j] < N);
        }
    auto linear = read(N + V);
    for (int s = 0; s < N; ++s)
        cost[s] = .5 * linear[s];
    for (int i = 0; i < V; ++i)
        flow[i] = linear[N + i];
    auto data = read(m * 6);
    constexpr double ratio = .8;
    for (int i = 0; i < m; ++i) {
        int x = data[6*i], y = data[6*i+1];
        assert(0 <= x && x < V && 0 <= y && y < V);
        for (int k : {x, y}) {
            speed[k]++;
            for (int j = 0; j <= k % 7; ++j)
                rate[slot[k][j]] += .5;
        }
        Edge e{x,y,{-1,-1,-1},data[6*i+5] / scale,0.,0.};
        double length = 1. + .5 * (x % 7 + y % 7);
        for (int j=0; j<3; ++j) {
            int k = data[6*i+2+j];
            if (k<0) break;
            assert(k<V);
            e.inner[j] = k;
            length += 1 + k%7;
            for (int t=0; t<=k%7; ++t) rate[slot[k][t]]++;
        }
        e.step = .995 / ratio / (2 + length);
        edges.push_back(e);
    }
    for (double &x : speed)
        x = ratio / max(1., x);
    for (double &x : rate)
        x = ratio / max(1., x);
}

void evaluate(const double *prices, const double *v) {
    for (int i = 0; i < V; ++i) {
        double t = 0;
        for (int j = 0; j <= i % 7; ++j)
            t += prices[slot[i][j]];
        whole[i] = t;
        first[i] = .5*t + v[i];
        second[i] = .5*t - v[i];
    }
}

// A primal-dual iteration for sparse linear inequalities. Take an
// extrapolated step, giving each violated inequality greater weight.
void step() {
    evaluate(lookp, lookv);
    fill_n(usage, V, 0.);
    fill_n(balance, V, 0.);
    fill_n(direction, N, 0.);
    for (Edge &e : edges) {
        int x = e.x, y = e.y;
        double z = e.charge - first[x] - second[y];
        for (int k : e.inner) {
            if (k<0) break;
            z -= whole[k];
        }
        e.weight = max(0., e.weight + e.step * z);
        for (int k : e.inner) {
            if (k<0) break;
            usage[k] += e.weight;
        }
        usage[x] += .5 * e.weight;
        usage[y] += .5 * e.weight;
        balance[x] += e.weight;
        balance[y] -= e.weight;
    }
    for (int i = 0; i < V; ++i) {
        double v = clamp(potential[i] + speed[i]*(balance[i]-flow[i]), -limit, limit);
        lookv[i] = 2*v - potential[i];
        potential[i] = v;
        for (int j = 0; j <= i % 7; ++j)
            direction[slot[i][j]] += usage[i];
    }
    for (int s = 0; s < N; ++s) {
        double q = max(lower, p[s] + rate[s]*(direction[s]-cost[s]));
        lookp[s] = 2*q - p[s];
        p[s] = q;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    init();
    vector<int64_t> answer(N+V);
    double best = numeric_limits<double>::infinity();
    for (int k = 1; k <= iterations; ++k) {
        step();
        if (k % steps != 0 && k != iterations)
            continue;
        evaluate(p, potential);
        // Distribute each remaining shortfall over the slots it uses.
        fill_n(direction, N, 0.);
        for (const Edge &e : edges) {
            double z = e.charge - first[e.x] - second[e.y];
            double length = 1. + .5*(e.x % 7 + e.y % 7);
            for (int i : e.inner) {
                if (i<0) break;
                z -= whole[i];
                length += 1 + i%7;
            }
            if (z <= 0)
                continue;
            z /= length;
            for (int i : {e.x, e.y, e.inner[0], e.inner[1], e.inner[2]})
                if (i>=0) for (int j = 0; j <= i % 7; ++j) {
                    int s = slot[i][j];
                    direction[s] = max(direction[s], z);
                }
        }
        double value = 0;
        for (int s = 0; s < N; ++s)
            value += cost[s] * (p[s] + direction[s]);
        for (int i = 0; i < V; ++i)
            value += flow[i] * potential[i];
        if (value < best) {
            best = value;
            for (int s = 0; s < N; ++s)
                answer[s] = llround(scale * (p[s] + direction[s]));
            for (int i = 0; i < V; ++i)
                answer[N+i] = llround(scale * potential[i]);
        }
    }
    cout.write(reinterpret_cast<const char *>(answer.data()), answer.size()*sizeof(int64_t));
}
