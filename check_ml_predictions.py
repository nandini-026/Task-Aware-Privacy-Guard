
import pandas as pd

from ml_relevance import predict_relevance

df = pd.read_csv("dataset/ml_training_dataset.csv")

print("\nML PREDICTION CHECK")
print("-------------------")

correct = 0

for _, row in df.iterrows():

    result = predict_relevance(
        row["task_description"],
        row["entity_type"]
    )

    expected = row["expected_decision"]
    predicted = result["action"]

    if expected == predicted:
        correct += 1

    else:
        print("\nIncorrect prediction:")
        print("Task:", row["task_description"])
        print("Entity:", row["entity_type"])
        print("Expected:", expected)
        print("Predicted:", predicted)
        print("Confidence:", round(result["confidence"], 3))

print("\nTotal records:", len(df))
print("Correct predictions:", correct)
print("Training-set accuracy:", round(correct / len(df), 4))
