#include <iostream>
#include <iomanip>
using namespace std;

int main() {
    int n;
    cin >> n;

    double oldPrice = 0, newPrice = 0;

    // Bảng giá hiện hành (6 bậc)
    int oldLimit[] = {50, 100, 200, 300, 400, 999999};
    int oldRate[] = {1728, 1786, 2074, 2612, 2919, 3015};

    // Bảng giá đề xuất (5 bậc)
    int newLimit[] = {100, 200, 400, 700, 999999};
    int newRate[] = {1728, 2074, 2612, 3111, 3457};

    int previous = 0;

    // Tính tiền theo bảng giá hiện hành
    for (int i = 0; i < 6; i++) {
        int used = min(n, oldLimit[i]) - previous;

        if (used > 0)
            oldPrice += used * oldRate[i];

        previous = oldLimit[i];

        if (n <= oldLimit[i])
            break;
    }

    previous = 0;

    // Tính tiền theo bảng giá đề xuất
    for (int i = 0; i < 5; i++) {
        int used = min(n, newLimit[i]) - previous;

        if (used > 0)
            newPrice += used * newRate[i];

        previous = newLimit[i];

        if (n <= newLimit[i])
            break;
    }

    // Chênh lệch sau VAT 10%
    double difference = (newPrice - oldPrice) * 1.1;

    cout << fixed << setprecision(2) << difference;

    return 0;
}
