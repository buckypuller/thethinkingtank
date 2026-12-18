# Level 1 | Computational reproduction

Freeze one release and inventory every applicable output, including scenario, units and exceptions. Define comparison tolerances from published precision before looking at residuals.

1. Reimplement the documented equations and decision logic independently using the release's stated inputs. Keep reference outputs separate from calculation inputs. Document ambiguous branches and test plausible interpretations.
2. Compare each result with its reference. Include absolute and relative differences, zero handling, rounding, missing values, caps and the controlling calculation. Check both intermediate and final results.
3. Test units, identifiers, omitted or duplicated pathways, boundary cases and expected monotonicity. Turn relevant historical corrections into regression tests.
4. Recheck discrepancies against documented exceptions, version changes and precision. Show the smallest reproducible example for each distinct suspected defect.

Return the implementation, test results, comparison table and a coverage summary by outcome. Pass a ranked list of influential inputs and unresolved discrepancies to Level 2, including influential inputs whose outputs matched.
