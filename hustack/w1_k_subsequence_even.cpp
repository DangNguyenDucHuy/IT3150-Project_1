#include <iostream>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;

    int a[100000];
    int sum = 0;
    int count = 0;

    // Calculate the sum of the first k elements
    for (int i = 0; i < n; i++) {
        cin >> a[i];

        if (i < k) {
            sum += a[i];
        }
    }

    // Check the first k-subsequence
    if (sum % 2 == 0) {
        count++;
    }

    // Check remaining k-subsequences
    for (int i = k; i < n; i++) {
        sum = sum - a[i - k] + a[i];

        if (sum % 2 == 0) {
            count++;
        }
    }

    cout << count;

    return 0;
}
