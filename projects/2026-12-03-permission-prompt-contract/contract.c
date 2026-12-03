#include "contract.h"

#include <string.h>

unsigned audit_prompt(const Prompt *prompt) {
    unsigned issues = ISSUE_NONE;
    if (prompt->purpose[0] == '\0') issues |= ISSUE_PURPOSE;
    if (strcmp(prompt->trigger, "launch") == 0) issues |= ISSUE_EARLY_TRIGGER;
    if (prompt->fallback[0] == '\0') issues |= ISSUE_FALLBACK;
    if (prompt->revoke_path[0] == '\0') issues |= ISSUE_REVOKE;
    return issues;
}

const char *status_label(unsigned issues) {
    if (issues == ISSUE_NONE) return "Contract complete";
    if (issues == ISSUE_EARLY_TRIGGER) return "Timing review";
    return "Contract incomplete";
}

int split_tsv(char *line, char **fields, size_t expected) {
    size_t count = 0;
    char *start = line;
    for (char *cursor = line;; ++cursor) {
        if (*cursor == '\t' || *cursor == '\0' || *cursor == '\n' || *cursor == '\r') {
            const char end = *cursor;
            *cursor = '\0';
            if (count >= expected) return 0;
            fields[count++] = start;
            if (end == '\t') {
                start = cursor + 1;
                continue;
            }
            return count == expected;
        }
    }
}

void html_escape(FILE *output, const char *text) {
    for (const char *cursor = text; *cursor; ++cursor) {
        switch (*cursor) {
            case '&': fputs("&amp;", output); break;
            case '<': fputs("&lt;", output); break;
            case '>': fputs("&gt;", output); break;
            case '"': fputs("&quot;", output); break;
            case '\'': fputs("&#39;", output); break;
            default: fputc(*cursor, output);
        }
    }
}
