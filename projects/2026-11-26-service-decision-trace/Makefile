CXX ?= g++
CXXFLAGS := -std=c++17 -Wall -Wextra -Wpedantic -Werror -O2

.PHONY: all test run clean

all: service-decision-trace

service-decision-trace: main.cpp engine.hpp
	$(CXX) $(CXXFLAGS) main.cpp -o $@

test-engine: test.cpp engine.hpp
	$(CXX) $(CXXFLAGS) test.cpp -o $@

test: test-engine
	./test-engine

run: service-decision-trace
	./service-decision-trace rules.csv sample-answers.csv sample-report.html

clean:
	rm -f service-decision-trace test-engine sample-report.html
