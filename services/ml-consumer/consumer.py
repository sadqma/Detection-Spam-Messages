"""Kafka consumer: reads spam-input, classifies text, publishes spam-output."""

import json
import os
import sys
from pathlib import Path

import joblib
from kafka import KafkaConsumer, KafkaProducer

ROOT = Path(__file__).resolve().parent.parent.parent
MODEL_PATH = ROOT / "ml" / "artifacts" / "spam_model.pkl"
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
INPUT_TOPIC = os.getenv("KAFKA_INPUT_TOPIC", "spam-input")
OUTPUT_TOPIC = os.getenv("KAFKA_OUTPUT_TOPIC", "spam-output")


def load_model():
    if not MODEL_PATH.exists():
        print(f"Model not found at {MODEL_PATH}. Run: python ml/train_model.py")
        sys.exit(1)
    return joblib.load(MODEL_PATH)


def main() -> None:
    model = load_model()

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

        prediction = int(model.predict([text])[0])
        proba = model.predict_proba([text])[0]
        confidence = float(proba[prediction])
        result = "Spam" if prediction == 1 else "Ham"

        print(f'"{text[:50]}..." -> {result} ({confidence:.2%})')

        producer.send(
            OUTPUT_TOPIC,
            {
                "requestId": request_id,
                "result": result,
                "confidence": confidence,
            },
        )
        producer.flush()


if __name__ == "__main__":
    main()
