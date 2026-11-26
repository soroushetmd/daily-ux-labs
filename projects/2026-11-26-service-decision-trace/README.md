# Service Decision Trace

A dependency-free C++17 prototype that turns fictional public-service eligibility rules into a transparent, accessible decision report.

## Problem

Eligibility tools often return a single yes/no result without showing which answers mattered, what information is missing, or what a person can do next. That makes both successful and unsuccessful outcomes difficult to trust or correct.

## Interaction

Provide a rules CSV and an answers CSV. The command-line tool evaluates each disclosed rule and generates a standalone HTML report. Every result retains the supplied answer, a plain-language reason, and a next action. The included program, criteria, and applicant are entirely fictional.

## UX decisions

- Missing information remains distinct from failing a rule.
- A failing rule is never hidden behind a composite score.
- The overall outcome uses cautious language: “ready to continue,” not “approved.”
- Each rule explains both the result and a possible next step.
- Invalid operations, malformed rows, duplicate fields, and non-numeric values stop generation with an error.
- The report clearly states that it is not an official assessment or legal advice.

## Accessibility

The generated report uses semantic headings, articles, definition lists, visible text statuses, strong focus styling, responsive layouts, and reduced-motion support. Colour reinforces meaning but never carries it alone.

## Stack and architecture

- C++17 standard library only
- Rules and answers supplied as CSV
- Pure evaluation functions separated from file I/O
- HTML escaping for all supplied content
- Standalone accessible HTML output
- Assertion-based engine test executable

## Build, test, and run

Requires a C++17 compiler and `make`.

```sh
make test
make run
```

Then open `sample-report.html` in a browser. To evaluate another fictional rule set:

```sh
./service-decision-trace rules.csv answers.csv report.html
```

## What I learned

Explainability is strongest when it is part of the data model rather than added as interface copy later. Keeping pass, fail, and missing states explicit makes the outcome easier to test and gives content designers room to provide a useful next action for every rule.

Designed and engineered by **Soroush Etemadfar**.
