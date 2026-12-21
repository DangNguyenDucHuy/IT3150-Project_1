
#include <bits/stdc++.h>
using namespace std;

using ll = long long;

struct Answer {
    string questionID;
    bool correct;
};

int toSeconds(const string& time) {
    int h = stoi(time.substr(0, 2));
    int m = stoi(time.substr(3, 2));
    int s = stoi(time.substr(6, 2));

    return h * 3600 + m * 60 + s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    // 1. Read question bank
    unordered_map<string, int> questionPoint;

    string questionID;
    int point;

    while (cin >> questionID) {
        if (questionID == "#") break;

        cin >> point;
        questionPoint[questionID] = point;
    }

    // 2. Read answer bank
    unordered_map<string, Answer> answerInfo;

    string answerID;
    int correct;

    while (cin >> answerID) {
        if (answerID == "#") break;

        cin >> questionID >> correct;

        answerInfo[answerID] = {questionID, correct == 1};
    }

    // 3. Read quiz logs
    // Key: UserID, TestID, QuestionID
    // Value: AnswerID, latest timestamp

    using Key = tuple<string, string, string>;
    using Value = pair<string, int>;

    map<Key, Value> latestAnswer;

    string userID, testID, timePoint;

    while (cin >> userID) {
        if (userID == "#") break;

        cin >> testID >> answerID >> timePoint;

        if (!answerInfo.count(answerID))
            continue;

        string qID = answerInfo[answerID].questionID;
        int timestamp = toSeconds(timePoint);

        Key key = make_tuple(userID, testID, qID);

        if (!latestAnswer.count(key) ||
            timestamp > latestAnswer[key].second) {

            latestAnswer[key] = {answerID, timestamp};
        }
    }

    // 4. Calculate scores
    map<pair<string, string>, ll> scores;

    for (const auto& entry : latestAnswer) {
        const Key& key = entry.first;
        const Value& value = entry.second;

        const string& user = get<0>(key);
        const string& test = get<1>(key);
        const string& qID = get<2>(key);

        const string& selectedAnswer = value.first;

        if (answerInfo[selectedAnswer].correct) {
            scores[{user, test}] += questionPoint[qID];
        }
    }

    // 5. Process queries
    string query;

    while (cin >> query) {
        if (query == "###") break;

        if (query == "?point_user_of_test") {
            cin >> userID >> testID;

            cout << scores[{userID, testID}] << '\n';
        }
    }

    return 0;
}
