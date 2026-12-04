---
name: technical-reports
description: Write, revise or review engineering reports that explain an implemented design or verify its calculations, figures and measured results. Also use for LaTeX builds and companion report editions.
---

# Technical Reports

Write for an engineer who wants to understand the design and consult its equations later. For a review, report findings and make edits only when requested. Use British English and SI units for new reports. Follow the project's notation and style when revising an existing report.

## Establish the Technical Account

1. Trace one input through the normal processing path. Record the quantity, units, reference and selection rule at each change of representation.
2. Locate the calculation behind each reported result. Check its inputs, bounds, fallback conditions and output against the prose. Link results to the governing equations and, where useful, to the calculation or data source.
3. Derive the central equation independently. Preserve the distinction between an ideal signal model, a discrete numerical estimate and a measured result.
4. Reproduce a representative result from the available inputs. Compare intermediate quantities so a discrepancy can be located before rounding hides it.
5. Report each material finding with its consequence. Identify whether a correction changes the equation, the numerical result or its interpretation.

A figure and its caption can agree because both use the same saved number. An independent calculation from the figure inputs tests that number. When two reported errors differ, check the eligible observations, weights, fitted parameters and evaluation interval for each. A residual from the fit and a prediction error on withheld observations answer different questions.

## Develop the Central Algorithm

Start with what one observation measures. Define a trial parameter, show its effect on individual observations and calculate the score for a complete trial. Only then derive the efficient method used by the design. Name the quantity that both calculations must preserve.

For a self-contained example, use the points (0, 1), (1, 3) and (2, 5) to illustrate a straight-line fit. For a trial slope *m*, the least-squares intercept is *3 − m*. The sum of squared vertical residuals is *2(m − 2)²*.

| Trial Slope | Fitted Intercept | Sum of Squared Residuals |
|---:|---:|---:|
| 1 | 2 | 2 |
| 2 | 1 | 0 |
| 3 | 0 | 2 |

A teaching figure can show the three trial lines on identical axes, then mark their scores on the objective curve below. The reader can trace a plotted point back to three observations. Adding a constant to every observed height changes the fitted intercept and preserves the entire score curve. This gives the reviewer a second check.

## Prepare the Editions

| Editorial Decision | Concise Technical Description | Expanded Explanation |
|---|---|---|
| Central algorithm | Give the criterion, assumptions and one worked figure. Allow this section more space than the supporting operations. | Build from one observation to one trial, the complete score and the efficient evaluation. Show why a competing solution can arise where relevant. |
| Supporting operations | State the equations, units, eligibility rules and interpretation of outputs. | Explain how each operation changes the quantity passed to the next stage. |
| Analogy | Use the physical or mathematical example directly. | A short, labelled textbook box can supply an analogy. Map its elements to the actual variables. |
| Shared material | Use the same symbols, example inputs and figure generator in both editions. | Add intermediate steps and figures where they answer a distinct technical question. |

Use headings such as **Parameter Estimation**, **Discrete Fourier Transform** or **Peak Ambiguity**. Describe the operation in the present tense. Put lengthy derivations, code listings and supporting data in appendices when the reader can follow the main argument without them. Refer to each appendix from the relevant discussion.

When splitting an existing report, preserve the reviewed text and figures in the companion directory first. Identify the concise revision from its contents and history. Build both editions independently.

## Build and Name the Outputs

Use the project's build entry point. Trace the dependencies from data and analysis tools to generated values, tables and figures. Regenerate affected outputs from their sources when available. Identify any results reproduced from archived intermediate values.

Give each final PDF a stable name that identifies its subject and edition, such as `coherent_carrier.pdf` and `coherent_carrier_expanded.pdf`. Use the document directory name as the output stem where it is already descriptive. A generic final name such as `report.pdf` causes clashes when PDFs are collected in one directory. Give each edition its own build directory so its figures and auxiliary files can use the same names safely.

For LaTeX reports, read [LaTeX Production](references/latex.md) for build commands, typesetting and rendered-page checks.

## Review the Deliverable

- Recalculate each worked trial by hand or with a small independent calculation. Compare the direct and efficient methods at the same parameter values.
- Replay a measured example when the inputs are available. State the precision of the comparison and identify any result supported only by archived values.
- Check figure axes, reference levels, units and normalisation against the calculation. Mark the worked trials on the curve. Identify ideal illustrations and measured observations in their captions.
- If the deliverable is a PDF, read it at normal size. Check that equations, captions and figures remain together and that page breaks preserve the argument.
- Give the reader the output paths and the substantive review findings. State what was reproduced and any remaining limits.

