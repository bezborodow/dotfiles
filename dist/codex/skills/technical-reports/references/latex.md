# LaTeX Production

## Build from the Intended Entry Point

Inspect the document class, preamble, figure generator and existing build command. Use the full build target when it generates tables, converts diagrams or assembles PDF attachments. Preserve the typeface, mathematical notation and unit conventions established by the document.

For a new standalone build, the following commands produce a named PDF from the source directory.

```sh
mkdir -p build/coherent_carrier
latexmk -pdf -interaction=nonstopmode -halt-on-error \
  -outdir=build/coherent_carrier -jobname=coherent_carrier report.tex
```

The job name controls the PDF name independently of the source name. Resolve figure paths relative to the typesetter's working directory. When editions share a builder through a symlink, identify the calling edition before resolving the script symlink.

## Typeset Equations and Figures

- Define symbols, units and time or frequency references at first use. Use a displayed equation for a criterion or result that the reader needs to locate again.
- Align a derivation at the relation signs. Use a short cases expression for a rule with branches. Keep the bounds or exceptional case adjacent to the equation. Label equations that results or later derivations cite.
- Use the document's unit package consistently. Confirm that a unit, sign or exponent survives the final line break.
- Prefer a vector PDF for a scientific plot. Size its axis labels for the final column width. Compare related panels on common scales when the magnitudes matter.
- Keep each caption with its figure. Name the input or case, what each panel shows and the meaning of marks that the axes do not explain.
- For an analogy in an expanded edition, use a short labelled box with a light rule, modest padding and legible greyscale contrast. Keep the derivation in the main text. With a boxed minipage, subtract twice the padding and twice the rule width from the available line width.

## Inspect the Built PDF

Run the full build after the final source or figure edit. Check the final log for undefined citations or references, missing glyphs and overfull boxes. Substitute the actual output name in the checks below.

```sh
pdfinfo build/coherent_carrier/coherent_carrier.pdf
pdftotext -layout build/coherent_carrier/coherent_carrier.pdf -
pdftoppm -f 1 -l 1 -r 110 -png build/coherent_carrier/coherent_carrier.pdf build/coherent_carrier/preview
```

Inspect the rendered pages that contain changed material and the pages immediately after them. Check plot legends, subscripts, minus signs and box margins. Text extraction can confirm a heading or caption but cannot detect an overlapping legend. A successful build can still leave a page containing only the last few lines of a paragraph.

Repair an awkward break by tightening prose, moving a break to a section boundary or adjusting the local figure layout. Rebuild and inspect the affected pages. For companion editions, verify the page sequence and shared figures in each PDF. Deliver the exact built paths.
