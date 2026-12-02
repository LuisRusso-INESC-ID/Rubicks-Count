PAPER ?= ../overleaf

.PHONY: test paper neutral web

test:
	python3 -m unittest discover -s tests -t .

paper:
	python3 report.py $(PAPER) > /dev/null

neutral:
	python3 neutral.py

web:
	python3 web.py
