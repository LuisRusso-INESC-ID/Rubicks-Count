PAPER ?= ../overleaf

.PHONY: test paper neutral web ctan

test:
	python3 -m unittest discover -s tests -t .

paper:
	python3 report.py $(PAPER) > /dev/null

neutral:
	python3 neutral.py

web:
	python3 web.py

CTAN = README.md LICENSE cubedraw.sty \
	cubedraw-doc.tex cubedraw-doc.pdf

ctan:
	python3 diagrams.py cubedraw/cubedraw.sty
	cd cubedraw && latexmk -pdf -silent cubedraw-doc.tex \
		&& latexmk -c cubedraw-doc.tex
	rm -f cubedraw.zip
	zip -q -X cubedraw.zip $(addprefix cubedraw/,$(CTAN))
