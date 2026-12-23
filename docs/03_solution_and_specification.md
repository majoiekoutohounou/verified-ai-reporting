# Solution and specification

```mermaid
flowchart TD
  A[Hospital files] --> B{Totals add up?<br/>No duplicate or gap?}
  B -- no --> X[Stop and call the data owner]
  B -- yes --> C[Table of approved figures]
  C --> D[Fixed sentences filled by code]
  D --> E[AI chooses and orders sentences]
  E --> F{Every fact word for word?<br/>Required figures present?<br/>Source unchanged?}
  F -- no --> X2[Not ready]
  F -- yes --> G[Person writes causes and opinions]
  G --> H[Director reads and signs]
```

## User stories

**1. As a director, I want each figure to come from the source.**
- A sentence in "Facts" is accepted only if the source can produce it word for word.
- The AI never types a figure.

**2. As a director, I want bad news to be impossible to forget.**
- Four figures are mandatory: attendances, share within 4 hours, emergency admissions, waits over 12 hours for a bed.
- Each appears with its level and its change over one month and one year.

**3. As a reader, I want to tell facts from opinions.**
- Causes, forecasts and judgements sit in a separate section, with an author's name.

**4. As a data owner, I want a signed report to stay linked to its source.**
- The report carries a fingerprint of the files. If a file changes, the signature is void.

## What the AI still does

It selects the sentences that matter this month, orders them and can suggest questions for the person who writes the comment. In this repository that choice is a fixed list: **the AI step is specified, not built**.

## Price of this choice

The text is drier. That is deliberate: a report that will be signed needs to be right before it needs to be elegant.
