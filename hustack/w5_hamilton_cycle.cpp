#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<vector<int>> adj;
vector<int> path;
vector<bool> visited;

bool hamilton(int pos) {
    // Da chon du n dinh
    if (pos == n) {
        return find(adj[path[pos - 1]].begin(),
                    adj[path[pos - 1]].end(),
                    path[0]) != adj[path[pos - 1]].end();
    }

    int u = path[pos - 1];

    for (int v : adj[u]) {
        if (!visited[v]) {
            visited[v] = true;
            path[pos] = v;

            if (hamilton(pos + 1))
                return true;

            visited[v] = false;
        }
    }

    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;

    while (T--) {
        cin >> n >> m;

        adj.assign(n + 1, vector<int>());
        visited.assign(n + 1, false);
        path.assign(n, 0);

        for (int i = 0; i < m; i++) {
            int u, v;
            cin >> u >> v;

            adj[u].push_back(v);
            adj[v].push_back(u);
        }

        if (n < 3) {
            cout << 0 << '\n';
            continue;
        }

        path[0] = 1;
        visited[1] = true;

        cout << (hamilton(1) ? 1 : 0) << '\n';
    }

    return 0;
}
