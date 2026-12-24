## Sentiment Classification Methodology

The application uses a pretrained Transformer-based NLP model from Hugging
Face:

**Model:** `cardiffnlp/twitter-roberta-base-sentiment-latest`

The model is based on the RoBERTa architecture and was trained on
sentiment-related text data. It classifies customer feedback as positive,
negative, or neutral. The application uses the pretrained model without
additional training or fine-tuning.

### How it works

1. The application combines each row's Review and Summary fields.
2. It cleans and normalizes the combined text.
3. The cleaned text is passed to the pretrained model for sentiment prediction.
4. The predicted sentiment is saved with the analyzed dataset and used to
   calculate the sentiment distribution and create visualizations.

## Text Cleaning and Preprocessing

Missing Review and Summary values are replaced with empty strings. The
application lowercases the combined feedback, removes URLs and HTML tags, and
collapses repeated whitespace. This normalized text is used for sentiment
classification and entity extraction. The application does not currently
remove stop words or apply stemming or lemmatization.

## Entity Extraction Methodology

Entity extraction combines spaCy's pretrained `en_core_web_sm` named-entity
recognition (NER) model with a deterministic product-name check:

1. The cleaned feedback is passed to spaCy NER.
2. Recognized `PRODUCT` entities are categorized as products; `ORG` entities
   as organizations; and `GPE`, `LOC`, and `FAC` entities as locations.
3. The row's `ProductName` value is also checked against the feedback,
   ignoring letter case. If the full product name appears and was not already
   found, it is added as a product entity.
4. Extracted entities are saved in the analyzed CSV, with separate columns for
   products, organizations, and locations.

The spaCy model performs the NER step. The product-name supplement is a direct
text match and does not use a model.

## Assumptions

- Customer reviews are primarily in English.
- The dataset contains `Review`, `Summary`, and `ProductName` columns.
- The pretrained sentiment model's three categories are suitable for this
  analysis.
- Product names available in the dataset represent product entities.
- Missing review and summary values are treated as empty strings.
- Product-name matching requires the full product name to appear in the
  feedback, ignoring letter case.

## Limitations

- The sentiment model was trained primarily on Twitter data, so its performance
  may vary on e-commerce reviews.
- Sentiment predictions are not guaranteed to be correct. Sarcasm, ambiguous
  language, and mixed sentiments can affect predictions.
- Long reviews are truncated to the model's maximum input length.
- spaCy's general-purpose NER model may miss or misclassify product,
  organization, and location names in e-commerce reviews.
- The product-name supplement only finds an exact full-name substring match
  (case-insensitive). Shortened names, spelling variations, and partial names
  may not match.
- A product name is added by the supplement only when it appears in the
  feedback; a value in the `ProductName` column alone does not guarantee it
  appears in the extracted-entity columns.
- Text preprocessing does not currently include stop-word removal, stemming,
  or lemmatization.
- The pretrained models require more computational resources than simple
  rule-based approaches.
