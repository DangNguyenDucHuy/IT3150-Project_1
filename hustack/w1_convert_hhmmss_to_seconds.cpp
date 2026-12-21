#include <iostream>
#include <string>
using namespace std;

int main() {
    string s;
    cin >> s;

    if (s.length() != 8 || s[2] != ':' || s[5] != ':') {
        cout << "INCORRECT";
        return 0;
    }

    // Check that all other characters are digits
    for (int i = 0; i < 8; i++) {
        if (i == 2 || i == 5) continue;

        if (s[i] < '0' || s[i] > '9') {
            cout << "INCORRECT";
            return 0;
        }
    }

    int hh = stoi(s.substr(0, 2));
    int mm = stoi(s.substr(3, 2));
    int ss = stoi(s.substr(6, 2));

    if (hh > 23 || mm > 59 || ss > 59) {
        cout << "INCORRECT";
    } else {
        cout << hh * 3600 + mm * 60 + ss;
    }

    return 0;
}
