PAPER ?= ../overleaf

.PHONY: test paper

test:
	python3 -m unittest discover -s tests -t .

paper:
	python3 report.py $(PAPER) > /dev/null
