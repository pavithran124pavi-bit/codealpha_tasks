"""FAQ matching: NLTK preprocessing + TF-IDF + cosine similarity."""
import csv
import math
from collections import Counter
from pathlib import Path

from nltk.stem import PorterStemmer
from nltk.tokenize import wordpunct_tokenize

FALLBACK = "Sorry, I don't have an answer for that. Please contact support@example.com."
STOP_WORDS = set("""a an the is are am was be i you we my your our me it this that
to of in on for and or can do does how what which when where will should would
there if with from have has get""".split())
stemmer = PorterStemmer()


def preprocess(text):
    """Lowercase, tokenize, drop punctuation and stop words, then stem."""
    tokens = wordpunct_tokenize(text.lower())
    return [stemmer.stem(t) for t in tokens if t.isalnum() and t not in STOP_WORDS]


def cosine(a, b):
    """Cosine similarity of two {word: weight} vectors."""
    dot = sum(weight * b.get(word, 0) for word, weight in a.items())
    size = math.hypot(*a.values()) * math.hypot(*b.values())
    return dot / size if size else 0.0


class FAQBot:
    def __init__(self, path=Path(__file__).with_name("faqs.csv"), threshold=0.3):
        with open(path, newline="", encoding="utf-8") as file:
            self.faqs = list(csv.DictReader(file))
        self.threshold = threshold
        documents = [preprocess(f["question"]) for f in self.faqs]
        counts = Counter(word for words in documents for word in set(words))
        # Rare words get a higher weight than common words (IDF)
        self.idf = {w: math.log((1 + len(documents)) / (1 + n)) + 1
                    for w, n in counts.items()}
        self.vectors = [self.vectorize(words) for words in documents]

    def vectorize(self, words):
        """TF-IDF vector; words not found in any FAQ are ignored."""
        return {w: n * self.idf[w] for w, n in Counter(words).items() if w in self.idf}

    def reply(self, question):
        """Return (answer, similarity score) for the closest FAQ."""
        query = self.vectorize(preprocess(question))
        scores = [cosine(query, vector) for vector in self.vectors]
        best = max(range(len(scores)), key=scores.__getitem__)
        if scores[best] < self.threshold:
            return FALLBACK, scores[best]
        return self.faqs[best]["answer"], scores[best]