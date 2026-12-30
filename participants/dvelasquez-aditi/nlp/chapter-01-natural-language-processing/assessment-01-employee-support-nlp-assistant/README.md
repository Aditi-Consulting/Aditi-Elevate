# Assessment 01 — Employee Support NLP Assistant

- Participant: Daniel Velasquez (`dvelasquez-aditi`)
- Area / chapter: Natural Language Processing — Chapter 01

## Assessment question
> Design an NLP pipeline for analyzing employee feedback. Include at least six stages.
>
> Expected answer may include: data collection, text cleaning and normalization, language
> detection, tokenization, sentiment classification, entity extraction, topic classification,
> dashboard or report generation, human review for uncertain results.
>
> **Assignment: Employee Support NLP Assistant.** Build an NLP application that processes
> employee IT-support queries. The application must: classify queries into at least five
> intents; extract at least three entity types; perform sentiment or urgency analysis; provide
> a response or route the request to the correct category; include a fallback flow for unknown
> or low-confidence queries; provide an evaluation report; include sample test data; explain
> model limitations and data requirements.
>
> **Practical rubric (60):** data preparation 8, intent classification 12, entity extraction 10,
> sentiment or urgency analysis 8, fallback and error handling 8, evaluation report 8, code
> quality and documentation 6.

## Where to find each item
| Requirement | Location |
| --- | --- |
| Pipeline design (9 stages) | `docs/pipeline-design.md` |
| Data preparation | `data/`, `src/preprocess.py` |
| Intent classification (7 intents) | `src/intent.py` |
| Entity extraction (6 types) | `src/entities.py` |
| Urgency and sentiment | `src/urgency.py` |
| Routing, fallback, error handling | `src/assistant.py` |
| Evaluation report | `reports/evaluation_report.md`, from `src/evaluate.py` |
| Sample test data | `data/test.csv` |
| Unit tests | `tests/test_assistant.py` |

## Setup and run
Python 3.9+. No model downloads or API keys.
```bash
pip install -r requirements.txt
python src/app.py "VPN keeps dropping on my laptop, urgent"   # one query
python src/app.py                                             # interactive
python src/evaluate.py                                        # rebuild the report
python -m pytest -q                                           # 13 tests
```

## How it works
1. **Validate:** empty, over-long, symbol-only and mostly non-Latin input goes straight to fallback.
2. **Classify:** word and character TF-IDF with logistic regression over password_reset,
   network_vpn, software_install, hardware_issue, email_issue, access_request and security_incident.
3. **Threshold:** below a confidence chosen on validation data, the query is `unknown` and goes to
   human triage. Security words override this and route to Security Operations.
4. **Extract:** APPLICATION, DEVICE, OPERATING_SYSTEM, ERROR_CODE, TICKET_ID and LOCATION.
5. **Prioritise:** rule-based urgency (low, medium, high; security is always high) and sentiment.
6. **Respond:** team and first-step guidance. Stated passwords, PINs and email addresses are
   masked in the output.

## Data
All data is synthetic and hand-written for this assessment.

| File | Rows | Use |
| --- | --- | --- |
| `data/train.csv` | 154 (22 per intent) | Fit the classifier |
| `data/validation.csv` | 24 (10 unknown) | Choose the confidence threshold |
| `data/test.csv` | 45 (10 unknown) | Final evaluation, with entity, urgency and sentiment labels |

## Results
| Measure (test set) | Result |
| --- | --- |
| Intent accuracy, including `unknown` | 0.733 |
| Intent macro F1 | 0.765 |
| Out-of-scope queries rejected | 6/10 |
| In-scope queries sent to triage / misrouted | 6/35 / 2/35 |
| Entity micro F1 | 1.000 (see limitation 3) |
| Urgency / sentiment accuracy | 0.933 / 0.867 |

**The test set was run twice.** The first run used 98 training rows (14 per intent) and scored
0.778 accuracy, 0.793 macro F1, 10/10 out-of-scope rejected and 9/35 in-scope sent to triage.
I then added 56 general training rows. Known intents were accepted more often, but off-topic
rejection fell from 10/10 to 6/10. Because that change followed a look at the test results,
the 0.733 figure is not from a completely untouched test set.

## Limitations
1. **Not ready for unattended routing.** Cross-validation accuracy is about 0.63, and hardware and
   software queries are often confused or rejected.
2. **Weak off-topic detection.** The classifier has no `unknown` class, and a threshold chosen on 24
   rows is unstable.
3. **Optimistic scores.** One author wrote all splits and the entity lists. A perfect entity score
   shows only that the rules cover known names; unlisted applications or cities are missed.
4. **One intent per query.** "My password is wrong and Outlook crashes" gets a single route.
5. **Shallow urgency and sentiment rules.** They miss negation, sarcasm and implied impact, and
   treat words such as "cannot" as negative.
6. **English only.** The check detects non-Latin script, so French or Spanish is not recognised.
7. **Partial redaction.** Only stated passwords, PINs and email addresses are masked.
8. **Keyword safety override.** It runs only on low-confidence queries and can raise false alarms.

## Data requirements for real use
- Historical tickets with the final resolver group as the label: at least a few hundred per intent.
- A large sample of real off-topic queries, to train an `unknown` class and set the threshold.
- Entity spans annotated by two people with agreement checked, then a trained NER model.
- Urgency taken from actual ticket priority.
- Removal of personal data, a retention policy and access control before any real query is stored.
- A time-based test split, and periodic relabelling to catch drift.
