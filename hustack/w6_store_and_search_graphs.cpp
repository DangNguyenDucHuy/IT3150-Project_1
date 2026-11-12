#include <bits/stdc++.h>
using namespace std;

struct Graph {
    int n, m;
    vector<vector<int>> adj;
    vector<int> deg;
    vector<vector<char>> a;
};

Graph readGraph() {
    Graph g;
    cin >> g.n >> g.m;

    g.adj.assign(g.n, {});
    g.a.assign(g.n, vector<char>(g.n, false));
    g.deg.assign(g.n, 0);

    for (int i = 0; i < g.m; i++) {
        int u, v;
        cin >> u >> v;
        --u;
        --v;

        if (!g.a[u][v]) {
            g.a[u][v] = g.a[v][u] = true;
            g.adj[u].push_back(v);
            g.adj[v].push_back(u);
            g.deg[u]++;
            g.deg[v]++;
        }
    }

    return g;
}

bool isomorphic(const Graph& A, const Graph& B) {
    int n = A.n;

    if (n != B.n || A.m != B.m)
        return false;

    vector<int> da = A.deg, db = B.deg;
    sort(da.begin(), da.end());
    sort(db.begin(), db.end());

    if (da != db)
        return false;

    vector<int> order(n);
    iota(order.begin(), order.end(), 0);

    sort(order.begin(), order.end(), [&](int u, int v) {
        return A.deg[u] > A.deg[v];
    });

    vector<int> candidates[n];

    for (int u = 0; u < n; u++) {
        for (int v = 0; v < n; v++) {
            if (A.deg[u] == B.deg[v])
                candidates[u].push_back(v);
        }
    }

    vector<int> match(n, -1);
    vector<bool> used(n, false);

    function<bool(int)> dfs = [&](int pos) {
        if (pos == n)
            return true;

        int u = order[pos];

        for (int v : candidates[u]) {
            if (used[v])
                continue;

            bool ok = true;

            for (int i = 0; i < pos; i++) {
                int x = order[i];
                int y = match[x];

                if (A.a[u][x] != B.a[v][y]) {
                    ok = false;
                    break;
                }
            }

            if (!ok)
                continue;

            match[u] = v;
            used[v] = true;

            if (dfs(pos + 1))
                return true;

            used[v] = false;
            match[u] = -1;
        }

        return false;
    };

    return dfs(0);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N;
    cin >> N;

    vector<Graph> graphs;
    unordered_map<int, vector<int>> byN;

    for (int i = 0; i < N; i++) {
        Graph g = readGraph();
        byN[g.n].push_back(graphs.size());
        graphs.push_back(move(g));
    }

    string token;
    cin >> token; // Ky tu #

    int K;
    cin >> K;

    while (K--) {
        Graph h = readGraph();
        bool found = false;

        auto it = byN.find(h.n);

        if (it != byN.end()) {
            for (int idx : it->second) {
                if (graphs[idx].m == h.m &&
                    isomorphic(graphs[idx], h)) {
                    found = true;
                    break;
                }
            }
        }

        cout << (found ? 1 : 0) << '\n';
    }

    return 0;
}
