#include "freshness.h"

#include <cctype>
#include <iomanip>
#include <sstream>
#include <stdexcept>

namespace {
bool leap(int year) {
    return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
}

int month_days(int year, int month) {
    static const int days[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    return month == 2 ? days[month] + (leap(year) ? 1 : 0) : days[month];
}
}

bool parse_date(const std::string& text, Date& result) {
    if (text.size() != 10 || text[4] != '-' || text[7] != '-') return false;
    for (std::size_t index = 0; index < text.size(); ++index) {
        if (index != 4 && index != 7 && !std::isdigit(static_cast<unsigned char>(text[index]))) return false;
    }
    result = {std::stoi(text.substr(0, 4)), std::stoi(text.substr(5, 2)), std::stoi(text.substr(8, 2))};
    if (result.year < 1900 || result.year > 9999 || result.month < 1 || result.month > 12) return false;
    return result.day >= 1 && result.day <= month_days(result.year, result.month);
}

long days_from_civil(const Date& date) {
    int year = date.year - (date.month <= 2 ? 1 : 0);
    const int era = (year >= 0 ? year : year - 399) / 400;
    const unsigned year_of_era = static_cast<unsigned>(year - era * 400);
    const unsigned shifted_month = static_cast<unsigned>(date.month + (date.month > 2 ? -3 : 9));
    const unsigned day_of_year = (153 * shifted_month + 2) / 5 + static_cast<unsigned>(date.day) - 1;
    const unsigned day_of_era = year_of_era * 365 + year_of_era / 4 - year_of_era / 100 + day_of_year;
    return static_cast<long>(era) * 146097L + static_cast<long>(day_of_era);
}

Status classify(const Document& document) {
    Date submission{};
    if (!parse_date(document.submission_on, submission)) {
        throw std::invalid_argument("invalid submission date in " + document.id);
    }
    if (document.issued_on.empty() || document.expires_on.empty()) {
        return document.required ? Status::Missing : Status::OptionalMissing;
    }
    Date issued{}, expires{};
    if (!parse_date(document.issued_on, issued) || !parse_date(document.expires_on, expires)) {
        throw std::invalid_argument("invalid ISO date in " + document.id);
    }
    const long issued_day = days_from_civil(issued);
    const long expiry_day = days_from_civil(expires);
    const long submission_day = days_from_civil(submission);
    if (expiry_day < issued_day) throw std::invalid_argument("expiry precedes issue date in " + document.id);
    if (issued_day > submission_day) throw std::invalid_argument("issue date follows submission in " + document.id);
    const long remaining = expiry_day - submission_day;
    if (remaining < 0) return Status::Expired;
    if (remaining <= 30) return Status::ReviewSoon;
    return Status::Valid;
}

const char* status_label(Status status) {
    switch (status) {
        case Status::Valid: return "Valid on submission";
        case Status::ReviewSoon: return "Review soon";
        case Status::Expired: return "Expired before submission";
        case Status::Missing: return "Required document missing";
        case Status::OptionalMissing: return "Optional document not supplied";
    }
    return "Unknown";
}

std::string html_escape(const std::string& text) {
    std::ostringstream output;
    for (char character : text) {
        switch (character) {
            case '&': output << "&amp;"; break;
            case '<': output << "&lt;"; break;
            case '>': output << "&gt;"; break;
            case '"': output << "&quot;"; break;
            case '\'': output << "&#39;"; break;
            default: output << character;
        }
    }
    return output.str();
}
