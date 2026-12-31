
import os
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(
    BASE_DIR, "dataset", "ml_training_dataset.csv"
)

MODEL_PATH = os.path.join(
    BASE_DIR, "ml_relevance_model.joblib"
)


def train_model():

    df = pd.read_csv(DATASET_PATH)

    required = {
        "task_description",
        "entity_type",
        "expected_decision"
    }

    if not required.issubset(df.columns):
        raise ValueError("Dataset is missing required columns.")

    df["expected_decision"] = (
        df["expected_decision"].str.upper().str.strip()
    )

    if not set(df["expected_decision"]).issubset({"MASK", "RETAIN"}):
        raise ValueError("Invalid decision labels.")

    X = df[["task_description", "entity_type"]]
    y = df["expected_decision"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    features = ColumnTransformer(
        transformers=[
            (
                "task_text",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    sublinear_tf=True
                ),
                "task_description"
            ),
            (
                "entity_type",
                OneHotEncoder(handle_unknown="ignore"),
                ["entity_type"]
            )
        ]
    )

    model = Pipeline([
        ("features", features),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\nIMPROVED ML MODEL EVALUATION")
    print("----------------------------")

    print("Training samples:", len(X_train))
    print("Testing samples:", len(X_test))

    print(
        "Accuracy:",
        round(accuracy_score(y_test, predictions), 4)
    )

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")

    print(
        confusion_matrix(
            y_test,
            predictions,
            labels=["RETAIN", "MASK"]
        )
    )

    joblib.dump(model, MODEL_PATH)

    print("\nImproved ML model saved successfully!")

    return model


def predict_relevance(task_description, entity_type):

    if not isinstance(task_description, str) or not task_description.strip():
        raise ValueError("Task description cannot be empty.")

    if not isinstance(entity_type, str) or not entity_type.strip():
        raise ValueError("Entity type cannot be empty.")

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError("Train the model first.")

    model = joblib.load(MODEL_PATH)

    sample = pd.DataFrame({
        "task_description": [task_description],
        "entity_type": [entity_type.upper().strip()]
    })

    probabilities = model.predict_proba(sample)[0]
    prediction = model.predict(sample)[0]

    confidence = float(max(probabilities))

    return {
        "action": prediction,
        "confidence": confidence,
        "method": "TF-IDF + OneHotEncoder + Logistic Regression"
    }


if __name__ == "__main__":

    train_model()

    print("\nSAMPLE PREDICTIONS")
    print("------------------")

    examples = [
        ("Prepare a contact directory", "PHONE_NUMBER"),
        ("Summarise this message", "EMAIL_ADDRESS"),
        ("Prepare a job application", "IN_AADHAAR"),
        ("Write a personal biography", "PERSON"),
        ("Extract and list the Aadhaar number", "IN_AADHAAR")
    ]

    for task, entity in examples:

        result = predict_relevance(task, entity)

        print("\nTask:", task)
        print("Entity:", entity)
        print("Decision:", result["action"])
        print("Confidence:", round(result["confidence"], 3))
