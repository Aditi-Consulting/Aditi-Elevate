# Part 1 — NLP pipeline for analysing employee feedback

Goal: turn free-text feedback (surveys, exit interviews, help-desk comments) into themes,
sentiment and actions that HR and IT can review.

```mermaid
flowchart LR
  A[1 Collect] --> B[2 Clean and redact] --> C[3 Detect language] --> D[4 Tokenise]
  D --> E[5 Sentiment] & F[6 Entities] & G[7 Topics]
  E & F & G --> H{Confident?}
  H -- yes --> I[9 Dashboard and reports]
  H -- no --> J[8 Human review] --> I
  J -. corrected labels .-> K[Retraining set]
```

| # | Stage | Input → output | Technique | Risk and control |
| --- | --- | --- | --- | --- |
| 1 | Data collection | Survey, ticket and interview exports → records with date, source, department | Scheduled connectors, deduplication | Consent and purpose stated; anonymous sources stay anonymous |
| 2 | Cleaning and normalisation | Raw text → clean text | Strip HTML and signatures, fix encoding, mask names, emails and IDs | Over-cleaning loses negation or emoji; keep the redacted original |
| 3 | Language detection | Text → language code | fastText language ID; route or translate non-English | Short text is unreliable; low scores go to review |
| 4 | Tokenisation | Text → sentences and tokens | spaCy for rules, subword tokeniser for transformers | Product names split badly; add custom terms |
| 5 | Sentiment classification | Sentence → negative, neutral, positive and score | Fine-tuned transformer, per sentence | Sarcasm and mixed opinions; calibrate the score |
| 6 | Entity extraction | Sentence → tools, teams, sites, policies | Gazetteer and NER model | New names are missed; review unmatched terms monthly |
| 7 | Topic classification | Sentence → pay, workload, tools, management, growth, other | Supervised multi-label classifier; clustering on "other" to find new themes | Label drift; track the size of "other" |
| 8 | Human review | Uncertain or sensitive items → corrected labels | Queue by confidence threshold; harassment or safety mentions always escalate | Restricted access; corrections feed retraining |
| 9 | Dashboard and reports | Labels → trends by theme, site and month | BI dashboard with monthly summary | Hide groups with fewer than 5 responses so individuals cannot be identified |

**Monitoring:** per-class precision and recall on a freshly labelled sample each quarter, the share of
items sent to review, and accuracy differences between languages and departments.
