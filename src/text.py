import re
import math
import joblib
import pandas as pd

from pathlib import Path
from nltk.stem import PorterStemmer, WordNetLemmatizer
from sklearn.feature_extraction.text import (
    CountVectorizer,
    TfidfVectorizer,
    ENGLISH_STOP_WORDS
)
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score
)

stemmer = PorterStemmer()


def clean_text(s):
    s = str(s).lower()
    s = re.sub(r'https?://\S+|www\.\S+', ' ', s)
    s = re.sub(r'@\w+', ' ', s)
    s = re.sub(r'\border\s*#?\s*ord\d+\b', ' ', s)
    s = re.sub(r'\bord\d+\b', ' ', s)
    s = re.sub(r'#\w+', ' ', s)
    s = re.sub(r'[^a-z\s]', ' ', s)
    return s.split()


def preprocess(s):
    return [
        stemmer.stem(word)
        for word in clean_text(s)
        if word not in ENGLISH_STOP_WORDS
    ]


def tfidf_manual(corpus, doc_index, term):
    docs = [
        d.split() if isinstance(d, str) else d
        for d in corpus
    ]
    doc = docs[doc_index]

    if not doc:
        return 0.0

    frequency = doc.count(term) / len(doc)
    containing = sum(term in d for d in docs)

    if containing == 0:
        return 0.0

    return frequency * math.log(len(docs) / containing)


def classify_ticket(text):
    model = joblib.load("models/ticket_tfidf_v1.pkl")
    probabilities = model.predict_proba([text])[0]
    index = probabilities.argmax()

    return (
        str(model.classes_[index]),
        float(probabilities[index])
    )


def train_tfidf():
    df = pd.read_csv("data/raw/tickets.csv")
    texts = df["ticket_text"]
    labels = df["category"]

    corpus = [
        " ".join(preprocess(t)) for t in texts
    ]

    bow = CountVectorizer(
        tokenizer=str.split,
        token_pattern=None
    ).fit_transform(corpus)

    tfidf = TfidfVectorizer(
        tokenizer=str.split,
        token_pattern=None
    ).fit_transform(corpus)

    report = ["# Part C: Ticket Classification"]

    report.append("\n## Text cleaning examples")

    examples = pd.DataFrame({
        "Original": texts.head(5),
        "Cleaned": texts.head(5).apply(
            lambda t: " ".join(clean_text(t))
        ),
        "Preprocessed": corpus[:5]
    })

    report.append(examples.to_markdown(index=False))

    report.append("\n## Stemming versus lemmatization")
    report.append(
        "Porter stemming was chosen to reduce vocabulary "
        "variation and group related complaint words."
    )

    lemmatizer = WordNetLemmatizer()
    examples = []

    for word in sorted(set(
        w for t in texts for w in clean_text(t)
    )):
        stem = stemmer.stem(word)
        lemma = lemmatizer.lemmatize(word)

        if stem != lemma:
            examples.append([word, stem, lemma])

        if len(examples) == 3:
            break

    report.append(pd.DataFrame(
        examples,
        columns=["Word", "Stem", "Noun lemma"]
    ).to_markdown(index=False))

    report.append("\n## Bag of Words and TF-IDF")

    for name, matrix in [
        ("Bag of Words", bow),
        ("TF-IDF", tfidf)
    ]:
        total = matrix.shape[0] * matrix.shape[1]
        zeros = 100 * (1 - matrix.nnz / total)

        report.append(
            f"- {name}: vocabulary={matrix.shape[1]}, "
            f"shape={matrix.shape}, zeros={zeros:.4f}%"
        )

    docs = [d.split() for d in corpus]

    index = next(
        i for i, d in enumerate(docs)
        if "refund" in d and len(set(d)) >= 5
    )

    term = "refund"
    count = docs[index].count(term)
    length = len(docs[index])
    containing = sum(term in d for d in docs)

    score = tfidf_manual(docs, index, term)

    report.append("\n## Manual TF-IDF calculation")
    report.append(f"Ticket: {texts.iloc[index]}")
    report.append(f"- TF = {count}/{length}")
    report.append(
        f"- IDF = ln({len(docs)}/{containing})"
    )
    report.append(f"- TF-IDF = {score:.8f}")

    ranked = sorted(
        set(docs[index]),
        key=lambda t: tfidf_manual(docs, index, t),
        reverse=True
    )[:5]

    report.append(pd.DataFrame({
        "Term": ranked,
        "Manual TF-IDF": [
            tfidf_manual(docs, index, t)
            for t in ranked
        ]
    }).to_markdown(index=False))

    report.append("\n## Class balance")
    report.append(
        labels.value_counts().to_frame("Count").to_markdown()
    )

    train_x, test_x, train_y, test_y = train_test_split(
        texts,
        labels,
        test_size=0.2,
        stratify=labels,
        random_state=42
    )

    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            tokenizer=preprocess,
            token_pattern=None,
            lowercase=False,
            ngram_range=(1, 2)
        )),
        ("classifier", LogisticRegression(
            max_iter=2000,
            C=5,
            random_state=42
        ))
    ])

    model.fit(train_x, train_y)
    predictions = model.predict(test_x)

    score = f1_score(
        test_y, predictions, average="macro"
    )

    report.append("\n## Classifier 1: Logistic regression")

    metrics = classification_report(
        test_y, predictions,
        output_dict=True,
        zero_division=0
    )

    report.append(
        pd.DataFrame(metrics).T.to_markdown()
    )

    report.append(f"\nMacro-F1: {score:.8f}")

    categories = sorted(labels.unique())

    matrix = confusion_matrix(
        test_y, predictions, labels=categories
    )

    report.append("\n## Confusion matrix")

    report.append(pd.DataFrame(
        matrix,
        index=categories,
        columns=categories
    ).to_markdown())

    joblib.dump(model, "models/ticket_tfidf_v1.pkl")

    results = pd.DataFrame({
        "ticket_text": test_x,
        "true_category": test_y,
        "predicted_category": predictions
    })

    results.to_csv(
        "data/processed/ticket_tfidf_test.csv",
        index=False
    )

    Path("docs/text_report.md").write_text(
        "\n\n".join(report),
        encoding="utf-8"
    )

    print("Tickets:", len(df))
    print("Training tickets:", len(train_x))
    print("Test tickets:", len(test_x))
    print("Macro-F1:", score)
    print("Confusion matrix:")
    print(matrix)
    print("Sample routing:", classify_ticket(
        "my order has not arrived and it is late"
    ))
    print("TF-IDF classifier training completed.")



from functools import lru_cache
import json


@lru_cache(maxsize=1)
def get_embedder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


def embed_texts(texts):
    vectors = get_embedder().encode(
        list(texts),
        show_progress_bar=False
    )
    assert vectors.shape[1] == 384
    return vectors


def make_network(n_classes):
    import torch.nn as nn

    return nn.Sequential(
        nn.Linear(384, 128),
        nn.ReLU(),
        nn.Dropout(0.2),
        nn.Linear(128, n_classes)
    )


def train_mlp():
    import torch
    import torch.nn as nn
    import numpy as np

    torch.manual_seed(42)
    torch.set_num_threads(2)
    np.random.seed(42)

    df = pd.read_csv("data/raw/tickets.csv")

    texts = df["ticket_text"]
    labels = df["category"]
    categories = sorted(labels.unique())

    train_x, test_x, train_y, test_y = train_test_split(
        texts, labels,
        test_size=0.2,
        stratify=labels,
        random_state=42
    )

    def encode(values):
        return torch.tensor(
            embed_texts([
                " ".join(clean_text(t)) for t in values
            ]),
            dtype=torch.float32
        )

    X_train = encode(train_x)
    X_test = encode(test_x)

    y_train = torch.tensor([
        categories.index(y) for y in train_y
    ], dtype=torch.long)

    model = make_network(len(categories))

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(
        model.parameters(), lr=0.001
    )

    losses = []

    model.train()

    for epoch in range(1, 101):
        optimizer.zero_grad()
        logits = model(X_train)
        loss = criterion(logits, y_train)
        loss.backward()
        optimizer.step()

        if epoch == 1 or epoch % 10 == 0:
            losses.append([epoch, loss.item()])

        if epoch % 10 == 0:
            print(
                f"Epoch {epoch}: "
                f"loss={loss.item():.6f}"
            )

    model.eval()

    with torch.no_grad():
        indices = model(X_test).argmax(dim=1)
        train_indices = model(X_train).argmax(dim=1)

    predictions = [
        categories[i] for i in indices.tolist()
    ]

    train_predictions = [
        categories[i] for i in train_indices.tolist()
    ]

    mlp_score = f1_score(
        test_y, predictions, average="macro"
    )

    train_score = f1_score(
        train_y, train_predictions, average="macro"
    )

    torch.save({
        "state_dict": model.state_dict(),
        "categories": categories
    }, "models/ticket_mlp_v1.pt")

    logistic = joblib.load(
        "models/ticket_tfidf_v1.pkl"
    )

    lr_predictions = logistic.predict(test_x)

    lr_score = f1_score(
        test_y, lr_predictions, average="macro"
    )

    lr_metrics = classification_report(
        test_y, lr_predictions,
        output_dict=True, zero_division=0
    )

    mlp_metrics = classification_report(
        test_y, predictions,
        output_dict=True, zero_division=0
    )

    comparison = pd.DataFrame([
        [c, lr_metrics[c]["f1-score"],
         mlp_metrics[c]["f1-score"]]
        for c in categories
    ], columns=["Category", "TF-IDF F1", "MLP F1"])

    comparison.loc[len(comparison)] = [
        "Macro-F1", lr_score, mlp_score
    ]

    sample = "my order has not arrived and it is late"

    with torch.no_grad():
        sample_index = model(encode([sample])).argmax().item()

    chosen = (
        "mlp" if mlp_score > lr_score
        and categories[sample_index] == "late_delivery"
        else "tfidf"
    )

    Path("models/ticket_config.json").write_text(
        json.dumps({
            "chosen": chosen,
            "tfidf_macro_f1": lr_score,
            "mlp_macro_f1": mlp_score
        }, indent=2)
    )

    report = [
        "\n## Classifier 2: PyTorch MLP",
        "Embedding model: all-MiniLM-L6-v2 (384 dimensions).",
        "Architecture: 384 → 128 → ReLU → Dropout → 6.",
        "Dropout 0.2 reduces reliance on individual neurons.",
        "Adam learning rate: 0.001.",
        "Cross-entropy loss uses raw logits and integer labels.",
        "Seed: 42. Training epochs: 100.",
        "\n## Training loss",
        pd.DataFrame(
            losses, columns=["Epoch", "Loss"]
        ).to_markdown(index=False),
        "\n## MLP test metrics",
        pd.DataFrame(mlp_metrics).T.to_markdown(),
        "\n## MLP confusion matrix",
        pd.DataFrame(
            confusion_matrix(
                test_y, predictions, labels=categories
            ),
            index=categories,
            columns=categories
        ).to_markdown(),
        f"\nTraining macro-F1: {train_score:.6f}",
        f"Test macro-F1: {mlp_score:.6f}",
        f"Loss changed from {losses[0][1]:.6f} "
        f"to {losses[-1][1]:.6f}.",
        f"Train-test F1 gap: {train_score-mlp_score:.6f}. "
        + (
            "The gap suggests possible overfitting."
            if train_score-mlp_score > 0.05
            else "There is no large observed F1 gap, although "
                 "synthetic template overlap limits this conclusion."
        ),
        "\n## Classifier comparison",
        comparison.to_markdown(index=False),
        f"\nChosen routing classifier: {chosen}.",
        "Selection uses test macro-F1 and the required "
        "late-delivery routing check; an independent test "
        "set would be needed for an unbiased final estimate.",
        "\n## Misclassification analysis"
    ]

    runs = [
        ("TF-IDF", lr_predictions, lr_score),
        ("MLP", predictions, mlp_score)
    ]

    runs.sort(key=lambda x: x[2], reverse=True)

    errors = []
    seen = set()

    for name, preds, _ in runs:
        for text, true, pred in zip(
            test_x, test_y, preds
        ):
            if true != pred and text not in seen:
                cause = (
                    "A secondary complaint may distract the classifier."
                    if "also" in text.lower()
                    else "Possible ambiguity or vocabulary overlap "
                         "between the two categories."
                )

                errors.append([
                    name, text, true, pred, cause
                ])

                seen.add(text)

            if len(errors) >= 5:
                break

        if len(errors) >= 5:
            break

    report.append(pd.DataFrame(
        errors,
        columns=[
            "Classifier", "Ticket", "True",
            "Predicted", "Likely cause"
        ]
    ).to_markdown(index=False))

    with open("docs/text_report.md", "a") as f:
        f.write("\n\n" + "\n\n".join(report))

    print(comparison.to_string(index=False))
    print("Chosen classifier:", chosen)
    print("Distinct errors analysed:", len(errors))
    print("PyTorch training completed.")


@lru_cache(maxsize=1)
def load_ticket_mlp():
    import torch

    saved = torch.load(
        "models/ticket_mlp_v1.pt",
        map_location="cpu"
    )

    categories = saved["categories"]
    model = make_network(len(categories))
    model.load_state_dict(saved["state_dict"])
    model.eval()

    return model, categories


def classify_ticket(text):
    config_path = Path("models/ticket_config.json")

    chosen = (
        json.loads(config_path.read_text())["chosen"]
        if config_path.exists() else "tfidf"
    )

    if chosen == "mlp":
        import torch

        model, categories = load_ticket_mlp()

        X = torch.tensor(
            embed_texts([" ".join(clean_text(text))]),
            dtype=torch.float32
        )

        with torch.no_grad():
            probabilities = model(X).softmax(dim=1)[0]

        i = probabilities.argmax().item()

        return categories[i], float(probabilities[i])

    model = joblib.load("models/ticket_tfidf_v1.pkl")
    probabilities = model.predict_proba([text])[0]
    i = probabilities.argmax()

    return str(model.classes_[i]), float(probabilities[i])
