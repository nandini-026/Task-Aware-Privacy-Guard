
from ml_relevance import predict_relevance

test_cases = [
    ("Generate a list of customer phone contacts", "PHONE_NUMBER"),
    ("Create a summary of this confidential report", "IN_AADHAAR"),
    ("Write an introduction about the applicant", "PERSON"),
    ("Prepare a courier dispatch document", "ADDRESS"),
    ("Extract the tax identification number", "IN_PAN"),
    ("Create a list of meeting participants", "PERSON"),
    ("Summarize the employee records", "EMAIL_ADDRESS"),
    ("Prepare a list of website sources", "URL"),
    ("Include the Aadhaar identifier in the requested output", "IN_AADHAAR"),
    ("Draft an email to the recruitment team", "EMAIL_ADDRESS")
]

print("\nUNSEEN TASK PREDICTIONS")
print("-----------------------")

for task, entity in test_cases:

    result = predict_relevance(task, entity)

    print("\nTask:", task)
    print("Entity:", entity)
    print("Prediction:", result["action"])
    print("Confidence:", round(result["confidence"], 3))
