#include <bits/stdc++.h>
using namespace std;

using ll = long long;

const int DAY = 86400;

int toSeconds(const string& time) {
    int h = stoi(time.substr(0, 2));
    int m = stoi(time.substr(3, 2));
    int s = stoi(time.substr(6, 2));

    return h * 3600 + m * 60 + s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int totalOrders = 0;
    ll totalRevenue = 0;

    unordered_map<string, ll> shopRevenue;
    unordered_map<string, ll> customerShopRevenue;

    vector<ll> revenue(DAY + 1, 0);

    string customer, product, shop, time;
    ll price;

    // Read orders
    while (cin >> customer) {
        if (customer == "#")
            break;

        cin >> product >> price >> shop >> time;

        int t = toSeconds(time);

        totalOrders++;
        totalRevenue += price;

        shopRevenue[shop] += price;

        // Customer + Shop
        string key = customer + "#" + shop;
        customerShopRevenue[key] += price;

        // Revenue at each second
        revenue[t] += price;
    }

    // Build prefix sum
    for (int i = 1; i <= DAY; i++) {
        revenue[i] += revenue[i - 1];
    }

    // Process queries
    string query;

    while (cin >> query) {
        if (query == "#")
            break;

        if (query == "?total_number_orders") {
            cout << totalOrders << '\n';
        }

        else if (query == "?total_revenue") {
            cout << totalRevenue << '\n';
        }

        else if (query == "?revenue_of_shop") {
            cin >> shop;

            cout << shopRevenue[shop] << '\n';
        }

        else if (query == "?total_consume_of_customer_shop") {
            cin >> customer >> shop;

            string key = customer + "#" + shop;

            cout << customerShopRevenue[key] << '\n';
        }

        else if (query == "?total_revenue_in_period") {
            string fromTime, toTime;

            cin >> fromTime >> toTime;

            int l = toSeconds(fromTime);
            int r = toSeconds(toTime);

            if (l > r) {
                cout << 0 << '\n';
            } else {
                cout << revenue[r] - (l > 0 ? revenue[l - 1] : 0)
                     << '\n';
            }
        }
    }

    return 0;
}
