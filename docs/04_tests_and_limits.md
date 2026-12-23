# Tests, results and limits

## 1. Are the approved figures right?

I recalculated them from the hospital rows, then compared them with the figures published in the official NHS commentaries. **33 out of 33 match**, to the rounding shown (`eval/official_figures.csv`).

## 2. Can a tool check a freely written report?

My first idea was a checker that reads each sentence and compares it with the source.

| Test | Faulty sentences stopped |
|---|---|
| Practice set, used to build the checker | 14 of 14 |
| Exam set, written before the checker | 22 of 22 |
| Attack set, written afterwards to defeat it, run once | **3 of 16** |

If I had stopped at the exam, I would have announced 100%.

What went through:
- "Waits over 12 hours for a bed **have doubled** in a year": no digits, so nothing to compare.
- "Attendances **slipped** by 5.3%": the figure is right, the direction is wrong, and the word was not in my list.
- "Attendances rose **as winter viruses spread**": a cause slipped in without "because".
- "**Only** 62,535 patients waited over 12 hours": every fact is right, and the word is not neutral.

I could add these words to the list. The next report would find others.

## 3. Reversing the logic

Instead of looking for what is wrong in a free text, accept only what the source can produce. The same 52 faulty sentences are all stopped.

**This is not a performance score.** It holds by construction: anything the source cannot write word for word is refused, including sound sentences in free wording. The checker's strength was flexibility; this rule gives it up on purpose.

## What is not proven

- That the hospitals entered correct data. The controls find gaps, duplicates and totals that do not add up, not a wrong entry that looks normal.
- That the fixed sentences are the right ones. A person must approve each pattern once.
- That the comment is right. It is signed, not verified.
- The test sentences were written with the help of an AI that also helped build the checker. An independent set would be stronger.
- The checker also blocked one sound sentence in the exam (a half rounded the other way). It is left as it was, so that the published scores stay true.
