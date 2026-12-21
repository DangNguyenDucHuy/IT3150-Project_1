#include <iostream>
using namespace std;

int main() {
    int n, x;
    cin >> n;

    long long sum = 0;

    for (int i = 0; i < n; i++) {
        cin >> x;
        sum += x;
    }

    cout << sum;

    return 0;
}
