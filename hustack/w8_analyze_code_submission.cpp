
#include <bits/stdc++.h>
using namespace std;

int toSeconds(const string& time) {
    int h = stoi(time.substr(0, 2));
    int m = stoi(time.substr(3, 2));
    int s = stoi(time.substr(6, 2));

    return h * 3600 + m * 60 + s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int totalSubmissions = 0;
    int totalErrors = 0;

    unordered_map<string, int> errorsByUser;
    unordered_map<string, int> pointsByUser;

    map<pair<string, string>, int> maxPoint;

    vector<int> times;

    // Read operational data
    string user, problem, time, status;
    int point;

    while (cin >> user) {
        if (user == "#") break;

        cin >> problem >> time >> status >> point;

        totalSubmissions++;

        int timestamp = toSeconds(time);
        times.push_back(timestamp);

        if (status == "ERR") {
            totalErrors++;
            errorsByUser[user]++;
        }

        auto key = make_pair(user, problem);

        maxPoint[key] = max(maxPoint[key], point);
    }

    // Calculate total points of each user
    for (const auto& entry : maxPoint) {
        const string& userID = entry.first.first;
        int bestPoint = entry.second;

        pointsByUser[userID] += bestPoint;
    }

    // Sort submission timestamps
    sort(times.begin(), times.end());

    // Process queries
    string query;

    while (cin >> query) {
        if (query == "#") break;

        if (query == "?total_number_submissions") {
            cout << totalSubmissions << '\n';
        }
        else if (query == "?number_error_submision") {
            cout << totalErrors << '\n';
        }
        else if (query == "?number_error_submision_of_user") {
            cin >> user;
            cout << errorsByUser[user] << '\n';
        }
        else if (query == "?total_point_of_user") {
            cin >> user;
            cout << pointsByUser[user] << '\n';
        }
        else if (query == "?number_submission_period") {
            string fromTime, toTime;
            cin >> fromTime >> toTime;

            int from = toSeconds(fromTime);
            int to = toSeconds(toTime);

            auto left = lower_bound(times.begin(), times.end(), from);
            auto right = upper_bound(times.begin(), times.end(), to);

            cout << right - left << '\n';
        }
    }

    return 0;
}
