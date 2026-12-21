#include <iostream>
#include <string>
using namespace std;

int main() {
    string s;
    cin >> s;

    // Check format YYYY-MM-DD
    if (s.length() != 10 || s[4] != '-' || s[7] != '-') {
        cout << "INCORRECT";
        return 0;
    }

    // Check remaining characters are digits
    for (int i = 0; i < 10; i++) {
        if (i == 4 || i == 7) continue;

        if (!isdigit(s[i])) {
            cout << "INCORRECT";
            return 0;
        }
    }

    int year = stoi(s.substr(0, 4));
    int month = stoi(s.substr(5, 2));
    int day = stoi(s.substr(8, 2));

    // Validate month and day
    if (month < 1 || month > 12 || day < 1 || day > 31) {
        cout << "INCORRECT";
    } else {
        cout << year << " " << month << " " << day;
    }

    return 0;
}
