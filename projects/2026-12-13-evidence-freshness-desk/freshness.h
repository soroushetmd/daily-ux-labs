#ifndef EVIDENCE_FRESHNESS_H
#define EVIDENCE_FRESHNESS_H

#include <string>

struct Date {
    int year;
    int month;
    int day;
};

struct Document {
    std::string id;
    std::string name;
    std::string issued_on;
    std::string expires_on;
    std::string submission_on;
    bool required;
};

enum class Status { Valid, ReviewSoon, Expired, Missing, OptionalMissing };

bool parse_date(const std::string& text, Date& result);
long days_from_civil(const Date& date);
Status classify(const Document& document);
const char* status_label(Status status);
std::string html_escape(const std::string& text);

#endif
