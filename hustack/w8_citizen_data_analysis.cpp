
#include <bits/stdc++.h>
using namespace std;

const string NO_PARENT = "0000000";

struct Person {
    string code;
    string dob;
    string father;
    string mother;
    bool alive;
};

int toDate(const string& s) {
    return stoi(s.substr(0, 4)) * 10000
         + stoi(s.substr(5, 2)) * 100
         + stoi(s.substr(8, 2));
}

// Hopcroft-Karp
struct HopcroftKarp {
    int n;
    vector<vector<int>> adj;
    vector<int> dist, matchL, matchR;

    HopcroftKarp(int n) : n(n) {
        adj.resize(n);
        dist.resize(n);
        matchL.assign(n, -1);
        matchR.assign(n, -1);
    }

    void addEdge(int u, int v) {
        adj[u].push_back(v);
    }

    bool bfs() {
        queue<int> q;
        bool found = false;

        for (int u = 0; u < n; u++) {
            if (matchL[u] == -1) {
                dist[u] = 0;
                q.push(u);
            } else {
                dist[u] = -1;
            }
        }

        while (!q.empty()) {
            int u = q.front();
            q.pop();

            for (int v : adj[u]) {
                int next = matchR[v];

                if (next == -1) {
                    found = true;
                } else if (dist[next] == -1) {
                    dist[next] = dist[u] + 1;
                    q.push(next);
                }
            }
        }

        return found;
    }

    bool dfs(int u) {
        for (int v : adj[u]) {
            int next = matchR[v];

            if (next == -1 ||
                (dist[next] == dist[u] + 1 && dfs(next))) {

                matchL[u] = v;
                matchR[v] = u;
                return true;
            }
        }

        dist[u] = -1;
        return false;
    }

    int maximumMatching() {
        int result = 0;

        while (bfs()) {
            for (int u = 0; u < n; u++) {
                if (matchL[u] == -1 && dfs(u)) {
                    result++;
                }
            }
        }

        return result;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    vector<Person> people;

    unordered_map<string, int> id;
    unordered_map<string, int> bornAt;

    string code, dob, father, mother;
    char alive;

    // 1. Read database
    while (cin >> code) {
        if (code == "*") break;

        cin >> dob >> father >> mother >> alive;

        string region;
        cin >> region;

        int idx = people.size();

        id[code] = idx;
        bornAt[dob]++;

        people.push_back({
            code, dob, father, mother, alive == 'Y'
        });
    }

    int n = people.size();

    // 2. Build family graph
    vector<vector<int>> graph(n);

    for (int i = 0; i < n; i++) {
        auto addParent = [&](const string& parent) {
            if (parent == NO_PARENT) return;

            if (!id.count(parent)) return;

            int p = id[parent];

            graph[i].push_back(p);
            graph[p].push_back(i);
        };

        addParent(people[i].father);
        addParent(people[i].mother);
    }

    // 3. Calculate most alive ancestor using DP
    vector<int> order(n);
    iota(order.begin(), order.end(), 0);

    sort(order.begin(), order.end(), [&](int a, int b) {
        return people[a].dob < people[b].dob;
    });

    vector<int> dp(n, 0);

    for (int u : order) {
        for (string parent : {
            people[u].father,
            people[u].mother
        }) {
            if (parent == NO_PARENT || !id.count(parent))
                continue;

            int p = id[parent];

            if (people[p].alive)
                dp[u] = max(dp[u], 1);

            if (dp[p] > 0)
                dp[u] = max(dp[u], dp[p] + 1);
        }
    }

    // 4. Build bipartition and calculate MIS
    vector<int> color(n, -1);
    bool bipartite = true;

    for (int i = 0; i < n; i++) {
        if (color[i] != -1) continue;

        queue<int> q;
        q.push(i);
        color[i] = 0;

        while (!q.empty()) {
            int u = q.front();
            q.pop();

            for (int v : graph[u]) {
                if (color[v] == -1) {
                    color[v] = color[u] ^ 1;
                    q.push(v);
                } else if (color[v] == color[u]) {
                    bipartite = false;
                }
            }
        }
    }

    int maxUnrelated = -1;

    if (bipartite) {
        vector<int> leftID(n, -1), rightID(n, -1);

        int leftCount = 0;
        int rightCount = 0;

        for (int i = 0; i < n; i++) {
            if (color[i] == 0)
                leftID[i] = leftCount++;
            else
                rightID[i] = rightCount++;
        }

        HopcroftKarp hk(leftCount);

        for (int u = 0; u < n; u++) {
            if (color[u] != 0) continue;

            for (int v : graph[u]) {
                hk.addEdge(leftID[u], rightID[v]);
            }
        }

        int matching = hk.maximumMatching();
        maxUnrelated = n - matching;
    }

    // 5. Prepare sorted birth dates
    vector<string> dates;

    for (const auto& p : people)
        dates.push_back(p.dob);

    sort(dates.begin(), dates.end());

    // 6. Process queries
    string query;

    while (cin >> query) {
        if (query == "***") break;

        if (query == "NUMBER_PEOPLE") {
            cout << n << '\n';
        }
        else if (query == "NUMBER_PEOPLE_BORN_AT") {
            string date;
            cin >> date;

            cout << bornAt[date] << '\n';
        }
        else if (query == "MOST_ALIVE_ANCESTOR") {
            string person;
            cin >> person;

            if (!id.count(person)) {
                cout << 0 << '\n';
            } else {
                cout << dp[id[person]] << '\n';
            }
        }
        else if (query == "NUMBER_PEOPLE_BORN_BETWEEN") {
            string from, to;
            cin >> from >> to;

            auto l = lower_bound(
                dates.begin(), dates.end(), from
            );

            auto r = upper_bound(
                dates.begin(), dates.end(), to
            );

            cout << r - l << '\n';
        }
        else if (query == "MAX_UNRELATED_PEOPLE") {
            cout << maxUnrelated << '\n';
        }
    }

    return 0;
}
