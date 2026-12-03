#include "contract.h"

#include <stdlib.h>
#include <string.h>

static int copy_field(char *destination, size_t size, const char *source, const char *name, size_t line) {
    if (strlen(source) >= size) {
        fprintf(stderr, "Input error: %s on line %zu is too long\n", name, line);
        return 0;
    }
    strcpy(destination, source);
    return 1;
}

static int valid_trigger(const char *trigger) {
    return strcmp(trigger, "launch") == 0 || strcmp(trigger, "contextual") == 0 || strcmp(trigger, "user-action") == 0;
}

static size_t load_prompts(const char *path, Prompt prompts[MAX_PROMPTS]) {
    FILE *input = fopen(path, "r");
    if (!input) {
        fprintf(stderr, "Input error: could not open %s\n", path);
        return 0;
    }
    char line[2048];
    if (!fgets(line, sizeof line, input) || strcmp(line, "id\tpermission\tpurpose\ttrigger\tfallback\trevoke_path\n") != 0) {
        fprintf(stderr, "Input error: TSV header is invalid\n");
        fclose(input);
        return 0;
    }
    size_t count = 0;
    size_t line_number = 1;
    while (fgets(line, sizeof line, input)) {
        ++line_number;
        if (line[0] == '\n' || line[0] == '\r') continue;
        if (count == MAX_PROMPTS) {
            fprintf(stderr, "Input error: maximum %d prompts supported\n", MAX_PROMPTS);
            fclose(input);
            return 0;
        }
        char *fields[6];
        if (!split_tsv(line, fields, 6)) {
            fprintf(stderr, "Input error: line %zu must contain six tab-separated fields\n", line_number);
            fclose(input);
            return 0;
        }
        if (fields[0][0] == '\0' || fields[1][0] == '\0' || fields[3][0] == '\0') {
            fprintf(stderr, "Input error: line %zu requires id, permission, and trigger\n", line_number);
            fclose(input);
            return 0;
        }
        if (!valid_trigger(fields[3])) {
            fprintf(stderr, "Input error: line %zu trigger must be launch, contextual, or user-action\n", line_number);
            fclose(input);
            return 0;
        }
        for (size_t prior = 0; prior < count; ++prior) {
            if (strcmp(prompts[prior].id, fields[0]) == 0) {
                fprintf(stderr, "Input error: duplicate id %s\n", fields[0]);
                fclose(input);
                return 0;
            }
        }
        Prompt *prompt = &prompts[count];
        if (!copy_field(prompt->id, sizeof prompt->id, fields[0], "id", line_number) ||
            !copy_field(prompt->permission, sizeof prompt->permission, fields[1], "permission", line_number) ||
            !copy_field(prompt->purpose, sizeof prompt->purpose, fields[2], "purpose", line_number) ||
            !copy_field(prompt->trigger, sizeof prompt->trigger, fields[3], "trigger", line_number) ||
            !copy_field(prompt->fallback, sizeof prompt->fallback, fields[4], "fallback", line_number) ||
            !copy_field(prompt->revoke_path, sizeof prompt->revoke_path, fields[5], "revoke_path", line_number)) {
            fclose(input);
            return 0;
        }
        ++count;
    }
    fclose(input);
    if (count == 0) fprintf(stderr, "Input error: TSV must contain at least one prompt\n");
    return count;
}

static void issue_list(FILE *output, unsigned issues) {
    if (issues == ISSUE_NONE) {
        fputs("<li>Purpose, timing, fallback, and revocation path are documented.</li>", output);
        return;
    }
    if (issues & ISSUE_PURPOSE) fputs("<li>Add a plain-language purpose before implementation.</li>", output);
    if (issues & ISSUE_EARLY_TRIGGER) fputs("<li>Review launch-time prompting; connect the request to visible user intent where possible.</li>", output);
    if (issues & ISSUE_FALLBACK) fputs("<li>Document what remains possible when permission is denied.</li>", output);
    if (issues & ISSUE_REVOKE) fputs("<li>Document where the user can later change this choice.</li>", output);
}

static int render_report(const char *path, const Prompt *prompts, size_t count) {
    FILE *output = fopen(path, "w");
    if (!output) {
        fprintf(stderr, "Input error: could not write %s\n", path);
        return 0;
    }
    size_t complete = 0, review = 0, incomplete = 0;
    for (size_t i = 0; i < count; ++i) {
        unsigned issues = audit_prompt(&prompts[i]);
        if (issues == ISSUE_NONE) ++complete;
        else if (issues == ISSUE_EARLY_TRIGGER) ++review;
        else ++incomplete;
    }
    fputs("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>Permission Prompt Contract</title><style>", output);
    fputs(":root{--ink:#1a1b22;--muted:#626571;--paper:#f2f0ea;--card:#fff;--line:#c9c6bd;--green:#17664f;--amber:#865600;--red:#9a3448;--blue:#274f78}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,sans-serif}main,footer{width:min(1050px,calc(100% - 2rem));margin:auto}main{padding:4rem 0 2rem}.eyebrow{margin:0;color:var(--blue);font-size:.75rem;font-weight:850;letter-spacing:.13em;text-transform:uppercase}h1{margin:.5rem 0;font:700 clamp(3.4rem,9vw,7rem)/.84 Georgia,serif;letter-spacing:-.06em}.lede{max-width:65ch;color:var(--muted);font-size:1.1rem}.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;margin:2rem 0;background:var(--line);border:1px solid var(--line);border-radius:16px;overflow:hidden}.metrics div{padding:1.2rem;background:var(--card)}.metrics strong,.metrics span{display:block}.metrics strong{font-size:2rem}.metrics span{color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:1rem}.card{padding:1.3rem;border:1px solid var(--line);border-top:6px solid var(--green);border-radius:15px;background:var(--card)}.card.review{border-top-color:var(--amber)}.card.incomplete{border-top-color:var(--red)}.card-head{display:flex;justify-content:space-between;gap:1rem;font-size:.76rem;text-transform:uppercase;letter-spacing:.07em}.card-head strong{color:var(--muted)}dl{margin:1rem 0}dl div{display:grid;grid-template-columns:8rem 1fr;padding:.45rem 0;border-top:1px solid var(--line)}dt{font-weight:800}dd{margin:0;color:var(--muted)}ul{padding-left:1.2rem}aside{margin-top:1rem;padding:1rem 1.2rem;border-left:5px solid var(--blue);background:#e1e8ec}aside p{margin:.25rem 0 0;color:var(--muted)}footer{padding:1rem 0 3rem;color:var(--muted)}:focus-visible{outline:3px solid var(--amber);outline-offset:3px}@media(max-width:720px){.grid{grid-template-columns:1fr}}@media(max-width:520px){.metrics{grid-template-columns:1fr}dl div{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}</style></head><body><main>", output);
    fputs("<header><p class=\"eyebrow\">Developer tool · privacy UX</p><h1>Permission Prompt<br>Contract</h1><p class=\"lede\">An inspectable review of whether fictional app permission prompts explain purpose, appear in context, preserve a fallback, and show how to reverse the choice.</p></header>", output);
    fprintf(output, "<div class=\"metrics\"><div><strong>%zu</strong><span>contracts complete</span></div><div><strong>%zu</strong><span>timing reviews</span></div><div><strong>%zu</strong><span>contracts incomplete</span></div></div><section class=\"grid\" aria-label=\"Permission contracts\">", complete, review, incomplete);
    for (size_t i = 0; i < count; ++i) {
        const Prompt *prompt = &prompts[i];
        unsigned issues = audit_prompt(prompt);
        const char *class_name = issues == ISSUE_NONE ? "complete" : issues == ISSUE_EARLY_TRIGGER ? "review" : "incomplete";
        fprintf(output, "<article class=\"card %s\"><div class=\"card-head\"><span>", class_name);
        html_escape(output, prompt->id);
        fputs("</span><strong>", output); html_escape(output, status_label(issues)); fputs("</strong></div><h2>", output); html_escape(output, prompt->permission); fputs("</h2><dl>", output);
        fputs("<div><dt>Purpose</dt><dd>", output); html_escape(output, prompt->purpose[0] ? prompt->purpose : "Not documented"); fputs("</dd></div>", output);
        fputs("<div><dt>Trigger</dt><dd>", output); html_escape(output, prompt->trigger); fputs("</dd></div>", output);
        fputs("<div><dt>Fallback</dt><dd>", output); html_escape(output, prompt->fallback[0] ? prompt->fallback : "Not documented"); fputs("</dd></div>", output);
        fputs("<div><dt>Change later</dt><dd>", output); html_escape(output, prompt->revoke_path[0] ? prompt->revoke_path : "Not documented"); fputs("</dd></div></dl><h3>Review notes</h3><ul>", output); issue_list(output, issues); fputs("</ul></article>", output);
    }
    fputs("</section><aside><strong>Prototype boundary</strong><p>This structural audit does not test operating-system behaviour, legal compliance, copy comprehension, or whether a permission is necessary. All prompts are fictional.</p></aside></main><footer>Designed and engineered by <strong>Soroush Etemadfar</strong>.</footer></body></html>", output);
    fclose(output);
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "Usage: permission-contract PROMPTS.tsv REPORT.html\n");
        return 2;
    }
    Prompt prompts[MAX_PROMPTS];
    size_t count = load_prompts(argv[1], prompts);
    if (count == 0) return 2;
    if (!render_report(argv[2], prompts, count)) return 2;
    printf("Wrote %zu permission contracts to %s\n", count, argv[2]);
    return 0;
}
