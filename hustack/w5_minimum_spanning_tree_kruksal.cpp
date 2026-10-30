#include <bits/stdc++.h>
using namespace std;

struct Edge {
    int u, v, w;

    bool operator<(const Edge& other) const {
        return w < other.w;
    }
};

const int MAXN = 100005;
int parent[MAXN], sz[MAXN];

int find(int u) {
    if (parent[u] == u)
        return u;

    return parent[u] = find(parent[u]);
}

bool unite(int u, int v) {
    u = find(u);
    v = find(v);

    if (u == v)
        return false;

    if (sz[u] < sz[v])
        swap(u, v);

    parent[v] = u;
    sz[u] += sz[v];

    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N, M;
    cin >> N >> M;

    vector<Edge> edges(M);

    for (int i = 0; i < M; i++) {
        cin >> edges[i].u >> edges[i].v >> edges[i].w;
    }

    sort(edges.begin(), edges.end());

    for (int i = 1; i <= N; i++) {
        parent[i] = i;
        sz[i] = 1;
    }

    long long ans = 0;
    int cnt = 0;

    for (const Edge& e : edges) {
        if (unite(e.u, e.v)) {
            ans += e.w;
            cnt++;

            if (cnt == N - 1)
                break;
        }
    }

    cout << ans << '\n';

    return 0;
}
