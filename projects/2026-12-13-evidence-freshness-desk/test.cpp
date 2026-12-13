#include "freshness.h"

#include <cassert>
#include <iostream>
#include <stdexcept>

int main() {
    Date date{};
    assert(parse_date("2028-02-29", date));
    assert(!parse_date("2027-02-29", date));
    assert(!parse_date("2027/02/20", date));

    const Date first{2027, 1, 1};
    const Date second{2027, 1, 31};
    assert(days_from_civil(second) - days_from_civil(first) == 30);

    Document valid{"D-1", "Identity record", "2026-01-01", "2027-12-31", "2027-03-01", true};
    assert(classify(valid) == Status::Valid);
    Document soon{"D-2", "Address record", "2026-12-01", "2027-03-20", "2027-03-01", true};
    assert(classify(soon) == Status::ReviewSoon);
    Document expired{"D-3", "Income record", "2026-01-01", "2027-02-28", "2027-03-01", true};
    assert(classify(expired) == Status::Expired);
    Document missing{"D-4", "Consent record", "", "", "2027-03-01", true};
    assert(classify(missing) == Status::Missing);
    missing.required = false;
    assert(classify(missing) == Status::OptionalMissing);

    bool invalid_submission = false;
    try {
        classify(Document{"D-0", "Missing with invalid plan", "", "", "not-a-date", true});
    } catch (const std::invalid_argument&) {
        invalid_submission = true;
    }
    assert(invalid_submission);

    bool rejected = false;
    try {
        classify(Document{"D-5", "Future record", "2027-04-01", "2028-04-01", "2027-03-01", true});
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    assert(rejected);
    assert(html_escape("A&B <C>") == "A&amp;B &lt;C&gt;");
    std::cout << "12 freshness checks passed\n";
}
