from collections import Counter, defaultdict
import math
import re

def tokens(text):
    return re.findall(r"[a-z0-9]+", str(text).lower())

def classify(text, training):
    """Tiny multinomial Naive Bayes model, trained locally on example utterances."""
    counts, totals, priors = {}, {}, {}
    vocabulary = set()
    for label, examples in training.items():
        counts[label] = Counter(t for example in examples for t in tokens(example))
        totals[label] = sum(counts[label].values())
        priors[label] = len(examples)
        vocabulary.update(counts[label])
    words = [t for t in tokens(text) if t in vocabulary]
    if not words:
        return {"label": "unknown", "confidence": 0.0}
    scores = {label: math.log(priors[label] / sum(priors.values())) +
              sum(math.log((counts[label][t] + 1) / (totals[label] + len(vocabulary))) for t in words)
              for label in training}
    highest = max(scores.values())
    probs = {label: math.exp(score - highest) for label, score in scores.items()}
    winner = max(probs, key=probs.get)
    return {"label": winner, "confidence": round(probs[winner] / sum(probs.values()), 3)}

def required(data, name):
    value = data.get(name)
    if not isinstance(value, str) or not value.strip() or len(value) > 2000:
        raise ValueError(f"{name}: provide 1–2000 characters")
    return value.strip()

def choice(data, name, choices):
    value = required(data, name)
    if value not in choices:
        raise ValueError(f"Invalid {name}")
    return value

def number(data, name, low, high):
    value = data.get(name)
    if isinstance(value, bool) or not isinstance(value, (int, str)) or not str(value).isdigit():
        raise ValueError(f"{name}: enter a whole number")
    value = int(value)
    if not low <= value <= high:
        raise ValueError(f"{name}: expected {low}–{high}")
    return value

def result(title, summary, metrics, rows, stages, status, actions, model, **extra):
    return dict(title=title, summary=summary, metrics=metrics, rows=rows,
                stages=stages, status=status, actions=actions, model=model, **extra)
