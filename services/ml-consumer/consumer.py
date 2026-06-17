"""Kafka consumer: classifies text with two ML models and publishes results."""

import json
import os
import sys
from pathlib import Path

import joblib
from kafka import KafkaConsumer, KafkaProducer

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "ml"))
from train_model import extract_features

ROOT = Path(__file__).resolve().parent.parent.parent
ARTIFACTS = ROOT / "ml" / "artifacts"
MODEL_PATHS = {
    "logistic_regression": ARTIFACTS / "spam_model_lr.pkl",
    "naive_bayes": ARTIFACTS / "spam_model_nb.pkl",
}
LEGACY_MODEL = ARTIFACTS / "spam_model.pkl"

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
INPUT_TOPIC = os.getenv("KAFKA_INPUT_TOPIC", "spam-input")
OUTPUT_TOPIC = os.getenv("KAFKA_OUTPUT_TOPIC", "spam-output")

MODEL_LABELS = {
    "logistic_regression": "Logistic Regression",
    "naive_bayes": "Naive Bayes",
}


def load_models() -> dict:
    models = {}
    for model_id, path in MODEL_PATHS.items():
        if path.exists():
            models[model_id] = joblib.load(path)
            continue
        if model_id == "logistic_regression" and LEGACY_MODEL.exists():
            models[model_id] = joblib.load(LEGACY_MODEL)
            print(f"Using legacy model for {model_id}: {LEGACY_MODEL}")
            continue
        print(f"Model not found: {path}")

    if not models:
        print("No models found. Run: python ml/train_model.py")
        sys.exit(1)
    return models


def predict_one(model, text: str) -> dict:
    prediction = int(model.predict([text])[0])
    proba = model.predict_proba([text])[0]
    confidence = float(proba[prediction])
    result = "Spam" if prediction == 1 else "Ham"
    return {"result": result, "confidence": confidence}


def main() -> None:
    models = load_models()
    print(f"Loaded models: {', '.join(models.keys())}")

    consumer = KafkaConsumer(
        INPUT_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        value_deserializer=lambda m: json.loads(m.decode("utf-8")),
        auto_offset_reset="earliest",
        group_id="ml-spam-consumer",
    )

    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BROKER,
        value_serializer=lambda m: json.dumps(m).encode("utf-8"),
    )

    print(f"ML consumer ready on {KAFKA_BROKER} ({INPUT_TOPIC} -> {OUTPUT_TOPIC})")

    for message in consumer:
        data = message.value
        text = data.get("text", "")
        request_id = data.get("requestId")

        model_results = {}
        for model_id, model in models.items():
            pred = predict_one(model, text)
            model_results[model_id] = {
                **pred,
                "name": MODEL_LABELS.get(model_id, model_id),
            }

        primary_id = (
            "logistic_regression"
            if "logistic_regression" in model_results
            else next(iter(model_results))
        )
        primary = model_results[primary_id]

        summary = ", ".join(
            f"{r['name']}: {r['result']} ({r['confidence']:.0%})"
            for r in model_results.values()
        )
        print(f'"{text[:50]}..." -> {summary}')

        producer.send(
            OUTPUT_TOPIC,
            {
                "requestId": request_id,
                "result": primary["result"],
                "confidence": primary["confidence"],
                "primaryModel": primary_id,
                "models": model_results,
            },
        )
        producer.flush()


if __name__ == "__main__":
    main()
