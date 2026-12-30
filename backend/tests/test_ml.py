from ml.train_classifier import CSV_PATH, load_complaints, train
from services.ml_service import predict_urgency


def test_load_complaints_has_200_plus_rows():
    texts, labels = load_complaints(CSV_PATH)
    assert len(texts) >= 200
    assert set(labels) == {"Low", "Medium", "Critical"}


def test_train_reports_critical_recall(tmp_path):
    model_out = tmp_path / "urgency_model.joblib"
    metrics = train(CSV_PATH, model_out)
    assert model_out.exists()
    assert metrics["train_size"] > metrics["test_size"] > 0
    assert 0.0 <= metrics["critical_recall"] <= 1.0


def test_predict_urgency_safety_and_model():
    assert predict_urgency("I see smoke") == "Critical"
    assert predict_urgency("Error E21 will not drain") in {"Low", "Medium", "Critical"}
