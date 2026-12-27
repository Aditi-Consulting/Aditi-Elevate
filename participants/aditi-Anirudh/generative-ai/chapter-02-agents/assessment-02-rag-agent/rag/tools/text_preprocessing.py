
import spacy

from functools import lru_cache


@lru_cache(maxsize=2)
def get_nlp(model_name: str = "en_core_web_sm"):

    return spacy.load(model_name)


def preprocess_text(
    text: str,
    model_name: str = "en_core_web_sm",
    remove_stopwords: bool = True,
    apply_lemmatization: bool = True,
    remove_punctuation: bool = True,
    lowercase: bool = True
):

    nlp = get_nlp(model_name)

    doc = nlp(text)

    cleaned_tokens = []
    lemmatized_tokens = []

    for token in doc:

        if remove_punctuation and token.is_punct:
            continue

        if token.is_space:
            continue

        if remove_stopwords and token.is_stop:
            continue

        if token.like_num:
            # Preserve numerical information.
            cleaned_tokens.append(token.text)

            lemmatized_tokens.append(token.text)
            continue

        word = token.text

        lemma = (
            token.lemma_
            if apply_lemmatization
            else token.text
        )

        if lowercase:

            word = word.lower()
            lemma = lemma.lower()

        cleaned_tokens.append(word)
        lemmatized_tokens.append(lemma)

    return {
        "cleaned_text": " ".join(cleaned_tokens),

        "lemmatized_text": " ".join(
            lemmatized_tokens
        )
    }
