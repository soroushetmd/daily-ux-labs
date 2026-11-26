#include "engine.hpp"
#include <cassert>
#include <iostream>

Rule rule(std::string operation = "equals", std::string expected = "yes") {
    return {"R-1", "Test rule", "answer", operation, expected, "Pass reason", "Fail reason", "Next step"};
}

int main() {
    assert((parse_csv_row("a,\"b, c\",d") == std::vector<std::string>{"a", "b, c", "d"}));
    assert(matches("yes", rule()));
    assert(matches("18", rule("at_least", "18")));
    assert(!matches("19", rule("at_most", "18")));

    auto passed = evaluate({rule()}, {{"answer", "yes"}});
    assert(passed[0].status == "meets");
    assert(overall_status(passed) == "ready");

    auto missing = evaluate({rule()}, {});
    assert(missing[0].status == "needs-info");
    assert(overall_status(missing) == "needs-info");

    auto failed = evaluate({rule()}, {{"answer", "no"}});
    assert(failed[0].status == "does-not-meet");
    assert(overall_status(failed) == "does-not-meet");

    const auto html = render_report(evaluate({rule()}, {{"answer", "<yes>"}}));
    assert(html.find("&lt;yes&gt;") != std::string::npos);
    assert(html.find("Soroush Etemadfar") != std::string::npos);

    bool rejected = false;
    try { matches("yes", rule("unknown", "yes")); } catch (const std::runtime_error&) { rejected = true; }
    assert(rejected);
    std::cout << "8 engine checks passed\n";
}
