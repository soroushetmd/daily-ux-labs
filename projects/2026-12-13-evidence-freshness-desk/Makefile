CXX ?= c++
CXXFLAGS := -std=c++17 -Wall -Wextra -Wpedantic -Werror -O2

.PHONY: all test run clean

all: evidence-freshness

evidence-freshness: main.cpp freshness.cpp freshness.h
	$(CXX) $(CXXFLAGS) main.cpp freshness.cpp -o $@

test-freshness: test.cpp freshness.cpp freshness.h
	$(CXX) $(CXXFLAGS) test.cpp freshness.cpp -o $@

test: test-freshness
	./test-freshness

run: evidence-freshness
	./evidence-freshness sample-documents.csv sample-report.html

clean:
	rm -f evidence-freshness test-freshness sample-report.html
