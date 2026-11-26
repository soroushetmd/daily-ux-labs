#include "engine.hpp"

#include <fstream>
#include <iostream>

std::vector<std::vector<std::string>> read_csv(const std::string& path) {
    std::ifstream input(path);
    if (!input) throw std::runtime_error("Could not open " + path);
    std::vector<std::vector<std::string>> rows;
    std::string line;
    while (std::getline(input, line)) if (!trim(line).empty()) rows.push_back(parse_csv_row(line));
    return rows;
}

std::vector<Rule> load_rules(const std::string& path) {
    const auto rows = read_csv(path);
    if (rows.size() < 2 || rows.front().size() != 8) throw std::runtime_error("Rules CSV needs eight columns and at least one rule");
    std::vector<Rule> rules;
    for (std::size_t i = 1; i < rows.size(); ++i) {
        if (rows[i].size() != 8) throw std::runtime_error("Invalid rule row " + std::to_string(i + 1));
        rules.push_back({rows[i][0], rows[i][1], rows[i][2], rows[i][3], rows[i][4], rows[i][5], rows[i][6], rows[i][7]});
    }
    return rules;
}

std::map<std::string, std::string> load_answers(const std::string& path) {
    const auto rows = read_csv(path);
    if (rows.empty() || rows.front().size() != 2) throw std::runtime_error("Answers CSV needs field,value columns");
    std::map<std::string, std::string> answers;
    for (std::size_t i = 1; i < rows.size(); ++i) {
        if (rows[i].size() != 2 || rows[i][0].empty()) throw std::runtime_error("Invalid answer row " + std::to_string(i + 1));
        if (!answers.emplace(rows[i][0], rows[i][1]).second) throw std::runtime_error("Duplicate answer field: " + rows[i][0]);
    }
    return answers;
}

int main(int argc, char** argv) {
    if (argc != 4) {
        std::cerr << "Usage: service-decision-trace RULES.csv ANSWERS.csv REPORT.html\n";
        return 2;
    }
    try {
        const auto findings = evaluate(load_rules(argv[1]), load_answers(argv[2]));
        std::ofstream output(argv[3]);
        if (!output) throw std::runtime_error("Could not write output file");
        output << render_report(findings);
        std::cout << "Wrote " << findings.size() << " explained decisions to " << argv[3] << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "Input error: " << error.what() << '\n';
        return 2;
    }
}
