# Command text and bar

Work 06 on the missing evidence in VRF-079 for an analyst reading a selected case. Same W and V package as synthesis/EVD-010. Use its abbreviations. Reconstruct the textual path and compare the closest plausible alternative, a number printed on the bar. No inference about native rendering or assistive output.

Q/panels/case_panel.py 52–60 creates a selectable plain-text summary above the bar. The bar has an accessible name and its text is disabled. Lines 83–101 hide both when a case is missing. Lines 141–162 ignore mismatched reports, set summary visibility by presence of a view, fill it from C/execution.py and calculate the bar separately. C/execution.py 99–115 and 141–161 use the following paths.

| Observation | Text and separately configured bar |
| --- | --- |
| Running, active view, exact, known three, completed two | Command line gives two of three. Bar value 66. |
| Same counts, open total | Two completed and three known, with an open scope. Bar has no determinate fraction. |
| Exact zero, completed zero | The line can give zero of zero. The active bar takes the indeterminate branch. |
| No known field | No command line. The rest of the summary can still be present. |
| Finished view with counts | The summary can retain the counts with the outcome. The bar is hidden. |
| Cancellation requested during running | The phase wording can change to the request and the time estimate disappears. This alone does not hide the bar or confirm a terminal cancellation. |

The line and bar use the same fallback for a missing completed count. An explicit zero takes precedence over a positive settled count. A first result in A/scenarios/runner.py 99–123 can precede any progress sample. Use these distinctions to correct the ordinary reading route. Return to 15. Reopen for changes to construction, visibility, data or wording.
