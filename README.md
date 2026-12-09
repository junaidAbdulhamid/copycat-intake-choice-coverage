# Intake Choice Coverage

A manual checklist can look complete when one special case is absent or when the examples disagree. This independent offline prototype compares a human-authored intake plan to reviewed examples and reports exactly where the evidence falls short.

The fictional library receives ordinary, large-print, and damaged books. The ordinary example matches its expected outcome. The two large-print examples disagree: one goes to the accessibility shelf, the other to ordinary shelving. There is no damaged-book example. A passing example does not erase a conflicting one.

## Run

Requires Python 3.9 or newer, no packages, network, or credentials.

```sh
python3 intake_coverage.py demo.json
python3 -m unittest -v
```

The demo intentionally returns **HOLD** (exit 1), with one **COVERED**, one **REVIEW**, and one **MISSING** choice. Exit 0 means every planned choice has matching evidence and no conflicting or unplanned examples. Exit 2 means the input is invalid.

Inputs contain a `required` map of choice IDs to expected outcome labels and an `examples` list of reviewed examples with unique `id`, `choice`, and `outcome` fields. Comparisons are exact; this is a check against the supplied plan, not proof that the plan itself is complete or correct.

## Scope

CopyCat AI's published product helps insurance agencies with intake and review. The portfolio experiment explores a separate documentation question: before approving an intake checklist, are the declared choices represented by consistent examples? The scenario and labels are invented. This does not process insurance documents or assess coverage, run any workflow, operate a browser, or integrate with CopyCat AI. No claim is made that CopyCat lacks an equivalent check.

[Current company profile](https://www.ycombinator.com/companies/copycat-ai) · [Current jobs](https://www.ycombinator.com/companies/copycat-ai/jobs)
