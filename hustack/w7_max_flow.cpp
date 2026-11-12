
#include <bits/stdc++.h>
using namespace std;

using ll = long long;

struct Edge {
    int to, rev;
    ll cap;
};

const ll INF = LLONG_MAX;

int n, m, s, t;
vector<vector<Edge>> adj;
vector<int> level, ptr;

void addEdge(int u, int v, ll cap) {
    Edge a = {v, (int)adj[v].size(), cap};
    Edge b = {u, (int)adj[u].size(), 0};

    adj[u].push_back(a);
    adj[v].push_back(b);
}

bool bfs() {
    fill(level.begin(), level.end(), -1);

    queue<int> q;
    q.push(s);
    level[s] = 0;

    while (!q.empty()) {
        int u = q.front();
        q.pop();

        for (const Edge &e : adj[u]) {
            if (e.cap > 0 && level[e.to] == -1) {
                level[e.to] = level[u] + 1;
                q.push(e.to);
            }
        }
    }

    return level[t] != -1;
}

ll dfs(int u, ll pushed) {
    if (pushed == 0) return 0;
    if (u == t) return pushed;

    for (int &cid = ptr[u]; cid < (int)adj[u].size(); cid++) {
        Edge &e = adj[u][cid];

        if (e.cap <= 0 || level[e.to] != level[u] + 1)
            continue;

        ll tr = dfs(e.to, min(pushed, e.cap));

        if (tr == 0) continue;

        e.cap -= tr;
        adj[e.to][e.rev].cap += tr;

        return tr;
    }

    return 0;
}

ll maxFlow() {
    ll flow = 0;

    while (bfs()) {
        fill(ptr.begin(), ptr.end(), 0);

        while (ll pushed = dfs(s, INF)) {
            flow += pushed;
        }
    }

    return flow;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> n >> m;
    cin >> s >> t;

    adj.resize(n + 1);
    level.resize(n + 1);
    ptr.resize(n + 1);

    for (int i = 0; i < m; i++) {
        int u, v;
        ll c;
        cin >> u >> v >> c;

        addEdge(u, v, c);
    }

    cout << maxFlow() << '\n';

    return 0;
}
