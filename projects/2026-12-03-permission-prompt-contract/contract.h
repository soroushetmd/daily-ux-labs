#ifndef PERMISSION_CONTRACT_H
#define PERMISSION_CONTRACT_H

#include <stddef.h>
#include <stdio.h>

#define MAX_TEXT 256
#define MAX_ID 64
#define MAX_PROMPTS 100

enum Issue {
    ISSUE_NONE = 0,
    ISSUE_PURPOSE = 1 << 0,
    ISSUE_EARLY_TRIGGER = 1 << 1,
    ISSUE_FALLBACK = 1 << 2,
    ISSUE_REVOKE = 1 << 3
};

typedef struct {
    char id[MAX_ID];
    char permission[MAX_ID];
    char purpose[MAX_TEXT];
    char trigger[MAX_ID];
    char fallback[MAX_TEXT];
    char revoke_path[MAX_TEXT];
} Prompt;

unsigned audit_prompt(const Prompt *prompt);
const char *status_label(unsigned issues);
int split_tsv(char *line, char **fields, size_t expected);
void html_escape(FILE *output, const char *text);

#endif
