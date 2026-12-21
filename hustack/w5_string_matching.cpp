#include <bits/stdc++.h>
using namespace std;

vector<int> buildLPS(const string& P) {
    int m = P.size();
    vector<int> lps(m, 0);

    for (int i = 1, len = 0; i < m; ) {
        if (P[i] == P[len]) {
            lps[i++] = ++len;
        } else if (len > 0) {
            len = lps[len - 1];
        } else {
            lps[i++] = 0;
        }
    }

    return lps;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string P, T;
    getline(cin, P);
    getline(cin, T);

    vector<int> lps = buildLPS(P);
    int i = 0, j = 0, ans = 0;
    int n = T.size(), m = P.size();

    while (i < n) {
        if (T[i] == P[j]) {
            i++;
            j++;
        }

        if (j == m) {
            ans++;
            j = lps[j - 1];
        } else if (i < n && T[i] != P[j]) {
            if (j > 0) {
                j = lps[j - 1];
            } else {
                i++;
            }
        }
    }

    cout << ans << '\n';
    return 0;
}
