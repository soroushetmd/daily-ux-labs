#include "contract.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static Prompt complete_prompt(void) {
    Prompt prompt = {"P-1", "Camera", "Scan a fictional equipment label", "user-action", "Enter the label manually", "Settings > Privacy > Camera"};
    return prompt;
}

int main(void) {
    Prompt prompt = complete_prompt();
    assert(audit_prompt(&prompt) == ISSUE_NONE);
    assert(strcmp(status_label(ISSUE_NONE), "Contract complete") == 0);

    prompt.purpose[0] = '\0';
    assert(audit_prompt(&prompt) & ISSUE_PURPOSE);
    prompt = complete_prompt();
    strcpy(prompt.trigger, "launch");
    assert(audit_prompt(&prompt) == ISSUE_EARLY_TRIGGER);
    assert(strcmp(status_label(ISSUE_EARLY_TRIGGER), "Timing review") == 0);

    prompt = complete_prompt();
    prompt.fallback[0] = '\0';
    prompt.revoke_path[0] = '\0';
    assert((audit_prompt(&prompt) & (ISSUE_FALLBACK | ISSUE_REVOKE)) == (ISSUE_FALLBACK | ISSUE_REVOKE));
    assert(strcmp(status_label(audit_prompt(&prompt)), "Contract incomplete") == 0);

    char row[] = "A\tCamera\t\tcontextual\tManual entry\tSettings\n";
    char *fields[6];
    assert(split_tsv(row, fields, 6));
    assert(strcmp(fields[2], "") == 0);
    assert(strcmp(fields[5], "Settings") == 0);

    char bad[] = "only\ttwo\n";
    assert(!split_tsv(bad, fields, 6));
    puts("8 contract checks passed");
    return 0;
}
