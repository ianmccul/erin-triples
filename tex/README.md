# LaTeX sources

[Erin Triples](../README.md) · [All printable notes](../pdf/README.md)

Each source has a PDF with the same base name. The [392 handout](../peal-392.pdf)
is at the top level so its shared link remains usable. The other
PDFs are in [pdf](../pdf/README.md).

To rebuild the [392 handout](peal-392.tex) with a TeX Live installation
including the required fonts, run these commands at the repository root.

~~~sh
work=$(mktemp -d)
pdflatex -halt-on-error -output-directory="$work" tex/peal-392.tex
pdflatex -halt-on-error -output-directory="$work" tex/peal-392.tex
~~~

The result is `peal-392.pdf` in the temporary directory.
