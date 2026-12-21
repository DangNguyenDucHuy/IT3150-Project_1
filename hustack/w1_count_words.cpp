#include <iostream>
#include <string>
#include <sstream>
using namespace std;

int main() {
    string line;
    int count = 0;

    while (getline(cin, line)) {
        stringstream ss(line);
        string word;

        while (ss >> word) {
            count++;
        }
    }

    cout << count;

    return 0;
}
