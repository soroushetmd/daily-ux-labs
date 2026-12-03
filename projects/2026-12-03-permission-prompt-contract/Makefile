CC ?= cc
CFLAGS := -std=c11 -Wall -Wextra -Wpedantic -Werror -O2

.PHONY: all test run clean

all: permission-contract

permission-contract: main.c contract.c contract.h
	$(CC) $(CFLAGS) main.c contract.c -o $@

test-contract: test.c contract.c contract.h
	$(CC) $(CFLAGS) test.c contract.c -o $@

test: test-contract
	./test-contract

run: permission-contract
	./permission-contract sample-prompts.tsv sample-report.html

clean:
	rm -f permission-contract test-contract sample-report.html
