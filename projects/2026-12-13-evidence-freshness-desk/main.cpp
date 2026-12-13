#include "freshness.h"

#include <array>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <unordered_set>
#include <vector>

namespace {
std::vector<std::string> split_csv(const std::string& line) {
    std::vector<std::string> fields;
    std::string field;
    bool quoted = false;
    for (std::size_t index = 0; index < line.size(); ++index) {
        const char character = line[index];
        if (character == '"') {
            if (quoted && index + 1 < line.size() && line[index + 1] == '"') {
                field.push_back('"');
                ++index;
            } else {
                quoted = !quoted;
            }
        } else if (character == ',' && !quoted) {
            fields.push_back(field);
            field.clear();
        } else if (character != '\r') {
            field.push_back(character);
        }
    }
    if (quoted) throw std::invalid_argument("unclosed CSV quote");
    fields.push_back(field);
    return fields;
}

std::vector<Document> load_documents(const std::string& path) {
    std::ifstream input(path);
    if (!input) throw std::runtime_error("could not open " + path);
    std::string line;
    if (!std::getline(input, line) || line != "id,document,issued_on,expires_on,submission_on,required") {
        throw std::invalid_argument("invalid CSV header");
    }
    std::vector<Document> documents;
    std::unordered_set<std::string> ids;
    std::size_t line_number = 1;
    while (std::getline(input, line)) {
        ++line_number;
        if (line.empty()) continue;
        const auto fields = split_csv(line);
        if (fields.size() != 6) throw std::invalid_argument("line " + std::to_string(line_number) + " must contain six fields");
        if (fields[0].empty() || fields[1].empty() || fields[4].empty()) throw std::invalid_argument("line " + std::to_string(line_number) + " requires id, document, and submission date");
        if (!ids.insert(fields[0]).second) throw std::invalid_argument("duplicate id: " + fields[0]);
        if (fields[5] != "yes" && fields[5] != "no") throw std::invalid_argument("required must be yes or no on line " + std::to_string(line_number));
        Document document{fields[0], fields[1], fields[2], fields[3], fields[4], fields[5] == "yes"};
        classify(document);
        documents.push_back(document);
    }
    if (documents.empty()) throw std::invalid_argument("CSV must contain at least one document");
    return documents;
}

const char* class_name(Status status) {
    switch (status) {
        case Status::Valid: return "valid";
        case Status::ReviewSoon: return "review";
        case Status::Expired: return "expired";
        case Status::Missing: return "missing";
        case Status::OptionalMissing: return "optional";
    }
    return "unknown";
}

void write_report(const std::string& path, const std::vector<Document>& documents) {
    std::ofstream output(path);
    if (!output) throw std::runtime_error("could not write " + path);
    std::array<int, 5> counts{};
    for (const auto& document : documents) ++counts[static_cast<std::size_t>(classify(document))];
    output << R"(<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Evidence Freshness Desk</title><style>
:root{--ink:#18201d;--muted:#606a66;--paper:#f1efe8;--card:#fff;--line:#c9c6bb;--valid:#1d6a50;--review:#936000;--expired:#a33b50;--missing:#6b3f86;--optional:#697277;--blue:#2d58a0}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,sans-serif}main,footer{width:min(1080px,calc(100% - 2rem));margin:auto}main{padding:4rem 0 2rem}.eyebrow{color:var(--blue);font-size:.76rem;font-weight:850;letter-spacing:.13em;text-transform:uppercase}h1{max-width:10ch;margin:.4rem 0;font:700 clamp(3.5rem,9vw,7rem)/.85 Georgia,serif;letter-spacing:-.06em}.lede{max-width:67ch;color:var(--muted);font-size:1.08rem}.metrics{display:grid;grid-template-columns:repeat(5,1fr);gap:1px;margin:2rem 0;background:var(--line);border:1px solid var(--line);border-radius:15px;overflow:hidden}.metrics div{padding:1rem;background:var(--card)}.metrics strong,.metrics span{display:block}.metrics strong{font-size:2rem}.metrics span{color:var(--muted);font-size:.84rem}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:1rem}.card{padding:1.2rem;border:1px solid var(--line);border-top:7px solid var(--optional);border-radius:15px;background:var(--card)}.card.valid{border-top-color:var(--valid)}.card.review{border-top-color:var(--review)}.card.expired{border-top-color:var(--expired)}.card.missing{border-top-color:var(--missing)}.card header{display:flex;justify-content:space-between;gap:1rem;font-size:.77rem;letter-spacing:.07em;text-transform:uppercase}.card header span{color:var(--muted)}.card h2{font-size:1.4rem}dl div{display:flex;justify-content:space-between;gap:1rem;padding:.45rem 0;border-top:1px solid var(--line)}dt{font-weight:750}dd{margin:0;color:var(--muted);text-align:right}aside{margin-top:1rem;padding:1rem 1.2rem;border-left:5px solid var(--blue);background:#e0e7f4}aside p{margin:.25rem 0;color:var(--muted)}footer{padding:1rem 0 3rem;color:var(--muted)}:focus-visible{outline:3px solid var(--review);outline-offset:3px}@media(max-width:760px){.grid{grid-template-columns:1fr}.metrics{grid-template-columns:repeat(2,1fr)}}@media(max-width:480px){dl div{display:block}dd{text-align:left}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}</style></head><body><main><p class="eyebrow">Public-service UX · document timing</p><h1>Evidence Freshness Desk</h1><p class="lede">A fictional structural review of whether documents will still be current on a planned submission date.</p><section class="metrics" aria-label="Freshness summary">)";
    output << "<div><strong>" << counts[0] << "</strong><span>Valid</span></div><div><strong>" << counts[1] << "</strong><span>Review soon</span></div><div><strong>" << counts[2] << "</strong><span>Expired</span></div><div><strong>" << counts[3] << "</strong><span>Missing</span></div><div><strong>" << counts[4] << "</strong><span>Optional</span></div></section><section class=\"grid\" aria-label=\"Document reviews\">";
    for (const auto& document : documents) {
        const Status status = classify(document);
        output << "<article class=\"card " << class_name(status) << "\"><header><span>" << html_escape(document.id) << "</span><strong>" << status_label(status) << "</strong></header><h2>" << html_escape(document.name) << "</h2><dl>";
        output << "<div><dt>Required</dt><dd>" << (document.required ? "Yes" : "No") << "</dd></div>";
        output << "<div><dt>Issued</dt><dd>" << (document.issued_on.empty() ? "Not supplied" : html_escape(document.issued_on)) << "</dd></div>";
        output << "<div><dt>Expires</dt><dd>" << (document.expires_on.empty() ? "Not supplied" : html_escape(document.expires_on)) << "</dd></div>";
        output << "<div><dt>Planned submission</dt><dd>" << html_escape(document.submission_on) << "</dd></div></dl></article>";
    }
    output << R"(</section><aside><strong>Prototype boundary</strong><p>This tool checks dates and presence only. It does not verify authenticity, completeness, legal validity, eligibility, or any real public-service requirement. All records are fictional.</p></aside></main><footer>Designed and engineered by <strong>Soroush Etemadfar</strong>.</footer></body></html>)";
}
}

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "Usage: evidence-freshness DOCUMENTS.csv REPORT.html\n";
        return 2;
    }
    try {
        const auto documents = load_documents(argv[1]);
        write_report(argv[2], documents);
        std::cout << "Wrote " << documents.size() << " document reviews to " << argv[2] << '\n';
    } catch (const std::exception& error) {
        std::cerr << "Input error: " << error.what() << '\n';
        return 2;
    }
    return 0;
}
