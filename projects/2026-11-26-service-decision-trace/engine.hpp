#pragma once

#include <algorithm>
#include <charconv>
#include <cctype>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

struct Rule {
    std::string id;
    std::string label;
    std::string field;
    std::string operation;
    std::string expected;
    std::string pass_text;
    std::string fail_text;
    std::string next_action;
};

struct Finding {
    Rule rule;
    std::string supplied;
    std::string status;
    std::string explanation;
};

inline std::string trim(std::string value) {
    auto not_space = [](unsigned char c) { return !std::isspace(c); };
    value.erase(value.begin(), std::find_if(value.begin(), value.end(), not_space));
    value.erase(std::find_if(value.rbegin(), value.rend(), not_space).base(), value.end());
    return value;
}

inline std::vector<std::string> parse_csv_row(const std::string& row) {
    std::vector<std::string> cells;
    std::string cell;
    bool quoted = false;
    for (std::size_t i = 0; i < row.size(); ++i) {
        const char c = row[i];
        if (c == '"') {
            if (quoted && i + 1 < row.size() && row[i + 1] == '"') {
                cell += '"';
                ++i;
            } else {
                quoted = !quoted;
            }
        } else if (c == ',' && !quoted) {
            cells.push_back(trim(cell));
            cell.clear();
        } else {
            cell += c;
        }
    }
    if (quoted) throw std::runtime_error("Unclosed quote in CSV row");
    cells.push_back(trim(cell));
    return cells;
}

inline double number(const std::string& value) {
    const std::string clean = trim(value);
    double result{};
    const auto parsed = std::from_chars(clean.data(), clean.data() + clean.size(), result);
    if (parsed.ec != std::errc{} || parsed.ptr != clean.data() + clean.size()) {
        throw std::runtime_error("Expected a number but received: " + value);
    }
    return result;
}

inline bool matches(const std::string& supplied, const Rule& rule) {
    if (rule.operation == "equals") return supplied == rule.expected;
    if (rule.operation == "at_least") return number(supplied) >= number(rule.expected);
    if (rule.operation == "at_most") return number(supplied) <= number(rule.expected);
    throw std::runtime_error("Unsupported operation: " + rule.operation);
}

inline std::vector<Finding> evaluate(const std::vector<Rule>& rules,
                                     const std::map<std::string, std::string>& answers) {
    std::vector<Finding> findings;
    for (const auto& rule : rules) {
        const auto answer = answers.find(rule.field);
        if (answer == answers.end() || trim(answer->second).empty()) {
            findings.push_back({rule, "Not provided", "needs-info",
                                "This answer is required before the rule can be evaluated."});
            continue;
        }
        const bool passed = matches(answer->second, rule);
        findings.push_back({rule, answer->second, passed ? "meets" : "does-not-meet",
                            passed ? rule.pass_text : rule.fail_text});
    }
    return findings;
}

inline std::string overall_status(const std::vector<Finding>& findings) {
    if (std::any_of(findings.begin(), findings.end(), [](const Finding& f) { return f.status == "does-not-meet"; }))
        return "does-not-meet";
    if (std::any_of(findings.begin(), findings.end(), [](const Finding& f) { return f.status == "needs-info"; }))
        return "needs-info";
    return "ready";
}

inline std::string escape_html(const std::string& input) {
    std::string output;
    for (const char c : input) {
        switch (c) {
            case '&': output += "&amp;"; break;
            case '<': output += "&lt;"; break;
            case '>': output += "&gt;"; break;
            case '"': output += "&quot;"; break;
            case '\'': output += "&#39;"; break;
            default: output += c;
        }
    }
    return output;
}

inline std::string render_report(const std::vector<Finding>& findings) {
    const std::string overall = overall_status(findings);
    const std::string headline = overall == "ready" ? "Ready to continue" :
        overall == "needs-info" ? "More information needed" : "Some current criteria are not met";
    std::ostringstream cards;
    for (const auto& finding : findings) {
        const std::string label = finding.status == "meets" ? "Meets" :
            finding.status == "needs-info" ? "Needs information" : "Does not meet";
        cards << "<article class=\"rule " << finding.status << "\"><div class=\"rule-head\"><span>"
              << escape_html(finding.rule.id) << "</span><strong>" << label << "</strong></div><h2>"
              << escape_html(finding.rule.label) << "</h2><dl><div><dt>Your answer</dt><dd>"
              << escape_html(finding.supplied) << "</dd></div><div><dt>Why this result</dt><dd>"
              << escape_html(finding.explanation) << "</dd></div><div><dt>Next action</dt><dd>"
              << escape_html(finding.rule.next_action) << "</dd></div></dl></article>";
    }
    return "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>Service Decision Trace</title><style>"
           ":root{--ink:#14213d;--muted:#526079;--paper:#f3f0e8;--card:#fffdf8;--line:#c9c3b5;--green:#176b52;--amber:#7a5200;--red:#963b3b}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,sans-serif}main,footer{width:min(960px,calc(100% - 2rem));margin:auto}main{padding:4rem 0 2rem}.eyebrow{text-transform:uppercase;letter-spacing:.13em;font-weight:800;font-size:.75rem;color:#365f75}h1{font:700 clamp(3rem,9vw,6.8rem)/.88 Georgia,serif;letter-spacing:-.055em;margin:.5rem 0}.lede{max-width:65ch;color:var(--muted);font-size:1.1rem}.summary{margin:2rem 0;padding:1.3rem;border:2px solid var(--ink);background:var(--card)}.summary strong{display:block;font-size:1.6rem}.grid{display:grid;gap:1rem}.rule{border:1px solid var(--line);border-left:7px solid var(--green);background:var(--card);padding:1.3rem}.rule.needs-info{border-left-color:var(--amber)}.rule.does-not-meet{border-left-color:var(--red)}.rule-head{display:flex;justify-content:space-between;gap:1rem;font-size:.78rem;text-transform:uppercase;letter-spacing:.08em}.rule h2{margin:.6rem 0;font-size:1.35rem}dl{margin:0}dl div{display:grid;grid-template-columns:10rem 1fr;border-top:1px solid var(--line);padding:.65rem 0}dt{font-weight:800}dd{margin:0;color:var(--muted)}aside{margin-top:1rem;padding:1rem;background:#e4edf0;border-left:5px solid #365f75}footer{padding:1rem 0 3rem;color:var(--muted)}:focus-visible{outline:3px solid #b45309;outline-offset:3px}@media(max-width:600px){dl div{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}</style></head><body><main><header><p class=\"eyebrow\">Public-service UX · explainable decisions</p><h1>Service<br>Decision Trace</h1><p class=\"lede\">A rule-by-rule explanation for a fictional community support program. This prototype shows how a decision was reached without hiding missing answers or collapsing everything into a score.</p></header><section class=\"summary\" aria-labelledby=\"outcome\"><span>Current outcome</span><strong id=\"outcome\">" +
           escape_html(headline) + "</strong></section><section class=\"grid\" aria-label=\"Decision details\">" + cards.str() +
           "</section><aside><strong>Prototype boundary</strong><p>This is a fictional service and a demonstration of decision transparency. It is not legal advice, an official eligibility assessment, or a substitute for a caseworker.</p></aside></main><footer>Designed and engineered by <strong>Soroush Etemadfar</strong>.</footer></body></html>";
}
