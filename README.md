# An AI wrote the report. How do you know it is true?

**A case study in AI business analysis.** The hospital group is fictional. The figures are real: monthly A&E statistics published by NHS England for November 2026, by hospital, with no patient data.

## The question

An AI writes the monthly activity report. It reads well. The director has to sign it and asks: *"How do I know this is true?"*

## The short answer

**Do not check the AI's text. Stop the AI from writing figures.**

1. The figures come from the source system, with one definition each.
2. Fixed sentences are filled by code. The AI only chooses and orders them.
   A [business dictionary](config/words.yml) fixes what each word means: "nearly a quarter" is allowed from 22% to just under 25%, "doubled" only around 100%.
3. Causes and opinions are written and signed by a person.

## Why: the test that changed my mind

I first built a tool that reads a free text and compares each sentence with the source.

| Test | Faulty sentences stopped |
|---|---|
| Sentences used to build the tool | 14 of 14 |
| Exam sentences | 22 of 22 |
| Sentences written to defeat it | **3 of 16** |

The exam said 100%. The attack said 19%. Sentences such as *"waits have doubled"* or *"attendances slipped by 5.3%"* went straight through. So I changed the design instead of adding words to a list.

## Three things the real data taught me

- Attendances **fell 1.2%** from October to November, and **rose 2.1%** per day. November is shorter.
- **3.6% more** patients were dealt with within 4 hours, yet their **share fell by 1.2 points**. Both are true.
- "Waited over 12 hours" is counted from the **decision to admit**, not from arrival.

A report can contain only correct figures and still mislead.

## Read the case

1. [Questions to the client](docs/01_questions_to_the_client.md)
2. [Traps found in the real files](docs/02_traps_in_the_data.md)
3. [Solution and specification](docs/03_solution_and_specification.md)
4. [Tests, results and limits](docs/04_tests_and_limits.md)
5. [Guide for the person who signs](docs/05_signing_guide.md)

See also the [report produced](reports/2026-11.md).

## Run it

Download three CSV files from NHS England into `data/`: [October and November 2026](https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/ae-attendances-and-emergency-admissions-2026-27/), and [November 2025, revised](https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/ae-attendances-and-emergency-admissions-2025-26/). Then:

```bash
pip install -r requirements.txt
python src/facts.py
python src/write.py
python src/gate.py reports/2026-11.md
pytest
```

## Limits

- The controls find gaps and totals that do not add up. They cannot find a wrong entry that looks normal.
- The step where an AI chooses the sentences is specified, not built.
- The test sentences were written with the help of an AI, not by an independent team.
- This work is not affiliated with or endorsed by the NHS.

*Majoie Koutohounou, AI Business Analyst*
