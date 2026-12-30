"""Trains the urgency classifier from a labelled CSV using a stratified train/test split."""
import csv
from pathlib import Path
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from config import BASE_DIR

CSV_PATH = BASE_DIR / "ml" / "complaints.csv"
MODEL_PATH = BASE_DIR / "ml" / "urgency_model.joblib"
LABELS = ["Low", "Medium", "Critical"]


def load_complaints(csv_path: Path = CSV_PATH) -> tuple[list[str], list[str]]:
    """Load complaint texts and urgency labels from a CSV file."""
    texts, labels = [], []
    with csv_path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            text, label = (row.get("text") or "").strip(), (row.get("label") or "").strip()
            if text and label in LABELS:
                texts.append(text)
                labels.append(label)
    return texts, labels


def train(csv_path: Path = CSV_PATH, model_path: Path = MODEL_PATH) -> dict:
    """Train on 80% of the CSV, evaluate on 20%, save the model, and return test metrics."""
    texts, labels = load_complaints(csv_path)
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2)),
        RandomForestClassifier(n_estimators=200, random_state=42, class_weight="balanced"),
    )
    model.fit(x_train, y_train)
    preds = model.predict(x_test)
    critical_recall = float(recall_score(y_test, preds, labels=["Critical"], average=None, zero_division=0)[0])
    report = classification_report(y_test, preds, labels=LABELS, zero_division=0)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    return {
        "train_size": len(x_train),
        "test_size": len(x_test),
        "critical_recall": critical_recall,
        "report": report,
    }


if __name__ == "__main__":
    metrics = train()
    print(f"Train samples: {metrics['train_size']}, Test samples: {metrics['test_size']}")
    print(metrics["report"])
    print(f"Critical recall: {metrics['critical_recall']:.3f}")
