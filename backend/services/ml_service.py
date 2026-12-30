import re
from functools import lru_cache
import joblib
from ml.train_classifier import MODEL_PATH, train

# Safety rules always win over the model
DANGER = re.compile(r"\b(smoke|smoking|burning|burnt|sparks?|sparking|shock|fire)\b", re.I)


@lru_cache
def _model():
    if not MODEL_PATH.exists():
        train()
    return joblib.load(MODEL_PATH)


def predict_urgency(text: str) -> str:
    if DANGER.search(text):
        return "Critical"
    return str(_model().predict([text])[0])
