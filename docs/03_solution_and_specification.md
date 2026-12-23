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

## The business dictionary

Figures alone make a dry text, and words are where reports go wrong. So each word has a numeric meaning, written in [`config/words.yml`](../config/words.yml):

| Words | Allowed when the change is |
|---|---|
| almost unchanged | under 1% |
| slightly up, slightly down | from 1% to under 3% |
| up by nearly a quarter | from 22% to under 25% |
| about doubled | from 95% to under 105% |

Here, waits of over 12 hours for a bed rose by 23.5% in a year. The report may say "up by nearly a quarter". It cannot say "doubled", and it cannot say "exploded", because that word is not in the dictionary.

**Why before writing and not after.** Used to check a free text, a dictionary is never complete: someone always finds a new word. Used to write, it does not need to be complete. A missing word is simply never used, and the figure stands alone.

The bounds are choices, not laws. The person in charge approves them once, in writing. The figure always stays next to the words.

## Price of this choice

The style stays plain. That is deliberate: a report that will be signed needs to be right before it needs to be elegant.
