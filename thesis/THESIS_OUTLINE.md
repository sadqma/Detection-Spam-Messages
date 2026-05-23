# Detection Spam Messages — Thesis Outline (English)

> Full thesis draft outline aligned with the implemented system. Expand each section to meet your university page requirements (~60–80 pages).

---

## Chapter 1: Introduction

### 1.1 Background
Electronic messaging (SMS, email) is ubiquitous. Unsolicited bulk messages (spam) waste user time, enable fraud, and increase infrastructure costs.

### 1.2 Problem Statement
Manual filtering does not scale. Automated classification must be accurate, responsive, and integrable into modern distributed systems.

### 1.3 Objectives
1. Design and implement a spam detection pipeline using machine learning.
2. Integrate **Apache Kafka** for asynchronous, decoupled message processing.
3. Provide a **web demonstration** of real-time classification with audit logging.
4. Evaluate model performance and system behavior under load.

### 1.4 Contributions
- End-to-end event-driven architecture (API → Kafka → ML → Kafka → API).
- Trained TF-IDF + Logistic Regression classifier on the SMS Spam Collection.
- Working demo with WebSocket delivery and PostgreSQL history.

### 1.5 Thesis Structure
Brief overview of Chapters 2–7.

---

## Chapter 2: Literature Review

### 2.1 Spam and Abuse in Messaging Systems
Definitions, economic impact, legal context (CAN-SPAM, GDPR relevance).

### 2.2 Classical Spam Detection
Rule-based filters, blacklists, Bayesian filters.

### 2.3 Machine Learning for Text Classification
Bag-of-words, TF-IDF, n-grams, SVM, Naive Bayes, neural approaches (brief).

### 2.4 Event-Driven and Stream Processing
Message queues vs. log-based systems; Kafka use cases in microservices.

### 2.5 Related Work Summary
Comparison table of prior systems and chosen approach rationale.

---

## Chapter 3: Requirements and System Design

### 3.1 Functional Requirements
| ID | Requirement |
|----|-------------|
| FR-1 | User submits message text for classification |
| FR-2 | System returns Spam or Ham label |
| FR-3 | Requests flow through Kafka topics |
| FR-4 | History and statistics are persisted and displayed |
| FR-5 | Health status of dependencies is exposed |

### 3.2 Non-Functional Requirements
Latency (&lt; 2s end-to-end locally), availability, scalability of ML consumers, maintainability.

### 3.3 Architecture Overview
Reference `docs/architecture.md` — include component diagram and sequence diagram.

### 3.4 Technology Stack
Node.js API, Python ML, Kafka 7.5, PostgreSQL 15, Docker Compose.

### 3.5 Kafka Topic Design
`spam-input`, `spam-output` payloads and consumer groups.

---

## Chapter 4: Data and Machine Learning Model

### 4.1 Dataset
**SMS Spam Collection** from [Kaggle (uciml/sms-spam-collection-dataset)](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset), originally from the UCI ML Repository (Almeida et al.). Document Kaggle download procedure, license, size, class distribution, sample messages, encoding (`latin-1`). State explicitly that no synthetic data was used.

### 4.2 Preprocessing
Label mapping (ham=0, spam=1), train/test split (80/20, stratified).

### 4.3 Feature Extraction
TF-IDF: max_features=5000, ngram_range=(1,2), English stop words.

### 4.4 Classifier
Logistic Regression — justification vs. Naive Bayes (optional comparison).

### 4.5 Training Procedure
Pipeline in scikit-learn; reproducibility (`random_state=42`).

### 4.6 Evaluation Results
Insert metrics from `ml/artifacts/metrics.txt`:
- Accuracy, Precision, Recall, F1
- Confusion matrix figure (`ml/artifacts/confusion_matrix.png`)
- Example misclassifications

### 4.7 Model Persistence
`joblib` serialization; inference latency notes.

---

## Chapter 5: Implementation

### 5.1 Repository Structure
Project layout under `Diploma Project/`.

### 5.2 Infrastructure
`docker-compose.yml`: Postgres, Zookeeper, Kafka.

### 5.3 API Service
REST endpoints (`/api/predict`, `/api/logs`, `/api/health`), WebSocket on port 8080, `request_id` for DB updates.

### 5.4 ML Consumer Service
Kafka consume/produce loop; `predict_proba` for confidence.

### 5.5 Web Application
UI features: examples, live result, history table, Chart.js doughnut.

### 5.6 Screenshots
Include UI screenshots and sample API JSON for defense demo.

---

## Chapter 6: Testing and Evaluation

### 6.1 ML Testing
Hold-out metrics; discussion of overfitting and generalization limits (English-only, SMS domain).

### 6.2 Integration Testing
Manual and UI testing: predict flow, WebSocket delivery, history delete/clear, example buttons.

### 6.3 Load and Stress Testing
- **Artillery** (`load-test/artillery/spam-stress.yml`) — warm-up, ramp, sustained peak (50 req/s), spike profile (`spam-spike.yml`).
- Compare enqueue latency vs. ML consumer backlog under peak load.

### 6.4 Kafka Resilience Experiment
Stop ML consumer → backlog; restart → processing resumes (describe steps).

### 6.5 Results Summary
Table comparing accuracy vs. latency trade-offs.

---

## Chapter 7: Conclusion and Future Work

### 7.1 Summary
Objectives met: Kafka pipeline, trained model, web demo.

### 7.2 Limitations
- Dataset domain (SMS) may not generalize to email or social media.
- Single-model approach; no deep learning comparison in scope.
- Local deployment only; no production hardening (auth, TLS).

### 7.3 Future Work
- Multilingual models; BERT/embeddings.
- Kubernetes deployment; multiple ML consumer replicas.
- Dead-letter queue (`spam-dlq`) and monitoring (Prometheus).
- User feedback loop for continuous retraining.

### 7.4 Closing Remarks

---

## Appendices

### A. API Specification
OpenAPI-style listing of endpoints and payloads.

### B. Sample Kafka Messages
JSON examples for input/output topics.

### C. Runbook
Copy from `docs/README.md`.

### D. Source Code Listing
Key excerpts: `train_model.py`, `consumer.py`, `index.js` (API).

---

## References (starter list)

1. Almeida, T. A., et al. SMS Spam Collection Data Set, UCI ML Repository.
2. Apache Kafka Documentation, Confluent.
3. Pedregosa, F., et al. Scikit-learn: Machine Learning in Python, JMLR 2011.
4. Hajela, G., et al. A Survey on Spam Detection Techniques, various surveys.
5. Kreps, J., et al. Kafka: a Distributed Messaging System for Log Processing.

---

## Figures checklist for submission

- [ ] System architecture diagram
- [ ] Sequence diagram (predict flow)
- [ ] Confusion matrix (`ml/artifacts/confusion_matrix.png`)
- [ ] Web UI screenshot (analyze + chart)
