#include <bits/stdc++.h>
using namespace std;

using ll = long long;

int totalTransactions = 0;
ll totalMoney = 0;

unordered_map<string, ll> moneyFrom;
unordered_map<string, int> id;
set<string> accounts;

vector<vector<int>> adj;
vector<bool> visited;

int getID(const string& s) {
    if (id.count(s))
        return id[s];

    int newID = id.size();
    id[s] = newID;
    adj.push_back({});
    return newID;
}

// DFS kiem tra chu trinh co dung k dinh
bool dfs(int u, int start, int k, int depth) {

    // Da di qua du k dinh
    if (depth == k) {
        return binary_search(
            adj[u].begin(),
            adj[u].end(),
            start
        );
    }

    for (int v : adj[u]) {
        if (!visited[v]) {
            visited[v] = true;

            if (dfs(v, start, k, depth + 1))
                return true;

            visited[v] = false;
        }
    }

    return false;
}

bool inspectCycle(const string& account, int k) {

    if (!id.count(account) || k <= 0)
        return false;

    int start = id[account];
    int n = id.size();

    if (k > n)
        return false;

    visited.assign(n, false);
    visited[start] = true;

    return dfs(start, start, k, 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string from, to, time, atm;
    ll money;

    // BLOCK 1: Read transactions
    while (cin >> from) {

        if (from == "#")
            break;

        cin >> to >> money >> time >> atm;

        totalTransactions++;
        totalMoney += money;

        accounts.insert(from);
        accounts.insert(to);

        moneyFrom[from] += money;

        int u = getID(from);
        int v = getID(to);

        adj[u].push_back(v);
    }

    // Remove duplicate edges
    for (auto& neighbors : adj) {
        sort(neighbors.begin(), neighbors.end());

        neighbors.erase(
            unique(neighbors.begin(), neighbors.end()),
            neighbors.end()
        );
    }

    // BLOCK 2: Process queries
    string query;

    while (cin >> query) {

        if (query == "#")
            break;

        if (query == "?number_transactions") {

            cout << totalTransactions << '\n';

        }
        else if (query == "?total_money_transaction") {

            cout << totalMoney << '\n';

        }
        else if (query == "?list_sorted_accounts") {

            for (const string& account : accounts)
                cout << account << " ";

            cout << '\n';

        }
        else if (query == "?total_money_transaction_from") {

            cin >> from;

            cout << moneyFrom[from] << '\n';

        }
        else if (query == "?inspect_cycle") {

            int k;
            cin >> from >> k;

            cout << (inspectCycle(from, k) ? 1 : 0)
                 << '\n';
        }
    }

    return 0;
}
