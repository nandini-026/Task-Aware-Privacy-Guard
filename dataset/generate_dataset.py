
import pandas as pd

data = [
    # Contact-related tasks
    ("Prepare a contact directory", "PHONE_NUMBER", "RETAIN"),
    ("Prepare a contact directory", "EMAIL_ADDRESS", "RETAIN"),
    ("Prepare a contact directory", "PERSON", "MASK"),
    ("Create a phone directory", "PHONE_NUMBER", "RETAIN"),
    ("Create a phone directory", "EMAIL_ADDRESS", "RETAIN"),
    ("Create a phone directory", "IN_PAN", "MASK"),
    ("Extract contact information", "PHONE_NUMBER", "RETAIN"),
    ("Extract contact information", "EMAIL_ADDRESS", "RETAIN"),
    ("Extract contact information", "IN_AADHAAR", "MASK"),
    ("List customer contact details", "PERSON", "RETAIN"),
    ("List customer contact details", "PHONE_NUMBER", "RETAIN"),
    ("List customer contact details", "CREDIT_CARD", "MASK"),

    # Summarisation tasks
    ("Summarise this message", "PHONE_NUMBER", "MASK"),
    ("Summarise this message", "EMAIL_ADDRESS", "MASK"),
    ("Summarise this message", "PERSON", "MASK"),
    ("Summarise the document", "IN_AADHAAR", "MASK"),
    ("Summarise the document", "IN_PAN", "MASK"),
    ("Summarise the document", "DATE_TIME", "RETAIN"),
    ("Prepare a short summary", "PHONE_NUMBER", "MASK"),
    ("Prepare a short summary", "PERSON", "MASK"),
    ("Prepare a short summary", "URL", "RETAIN"),

    # Personal writing
    ("Write a personal biography", "PERSON", "RETAIN"),
    ("Write a personal biography", "PHONE_NUMBER", "MASK"),
    ("Write a personal biography", "EMAIL_ADDRESS", "MASK"),
    ("Draft a personal introduction", "PERSON", "RETAIN"),
    ("Draft a personal introduction", "IN_AADHAAR", "MASK"),
    ("Write a personalised letter", "PERSON", "RETAIN"),
    ("Write a personalised letter", "RESIDENTIAL_ADDRESS", "MASK"),

    # Job applications
    ("Prepare a job application", "PERSON", "RETAIN"),
    ("Prepare a job application", "EMAIL_ADDRESS", "RETAIN"),
    ("Prepare a job application", "IN_AADHAAR", "MASK"),
    ("Prepare a job application", "IN_PAN", "MASK"),
    ("Draft my resume", "PERSON", "RETAIN"),
    ("Draft my resume", "PHONE_NUMBER", "RETAIN"),
    ("Draft my resume", "CREDIT_CARD", "MASK"),
    ("Write a cover letter", "PERSON", "RETAIN"),
    ("Write a cover letter", "EMAIL_ADDRESS", "RETAIN"),
    ("Write a cover letter", "IN_AADHAAR", "MASK"),

    # Address and delivery
    ("Extract delivery details", "ADDRESS", "RETAIN"),
    ("Extract delivery details", "LOCATION", "RETAIN"),
    ("Extract delivery details", "PHONE_NUMBER", "RETAIN"),
    ("Extract delivery details", "IN_AADHAAR", "MASK"),
    ("Prepare a shipping label", "ADDRESS", "RETAIN"),
    ("Prepare a shipping label", "PHONE_NUMBER", "RETAIN"),
    ("Prepare a shipping label", "CREDIT_CARD", "MASK"),
    ("Find the delivery location", "LOCATION", "RETAIN"),
    ("Find the delivery location", "RESIDENTIAL_ADDRESS", "RETAIN"),

    # Financial tasks
    ("Prepare a financial summary", "CREDIT_CARD", "MASK"),
    ("Prepare a financial summary", "IN_PAN", "MASK"),
    ("Prepare a financial summary", "PERSON", "RETAIN"),
    ("Review financial records", "IN_AADHAAR", "MASK"),
    ("Review financial records", "IN_PAN", "MASK"),
    ("Review financial records", "DATE_TIME", "RETAIN"),

    # Website and technical tasks
    ("List website references", "URL", "RETAIN"),
    ("List website references", "EMAIL_ADDRESS", "MASK"),
    ("Extract website links", "URL", "RETAIN"),
    ("Extract website links", "PHONE_NUMBER", "MASK"),
    ("Prepare a technical report", "IP_ADDRESS", "RETAIN"),
    ("Prepare a technical report", "PERSON", "MASK"),
    ("Document server details", "IP_ADDRESS", "RETAIN"),
    ("Document server details", "IN_AADHAAR", "MASK"),

    # Meeting tasks
    ("Prepare a meeting schedule", "DATE_TIME", "RETAIN"),
    ("Prepare a meeting schedule", "PERSON", "RETAIN"),
    ("Prepare a meeting schedule", "PHONE_NUMBER", "MASK"),
    ("Create an event invitation", "DATE_TIME", "RETAIN"),
    ("Create an event invitation", "PERSON", "RETAIN"),
    ("Create an event invitation", "CREDIT_CARD", "MASK"),

    # Email tasks
    ("Write a professional email", "PERSON", "RETAIN"),
    ("Write a professional email", "EMAIL_ADDRESS", "RETAIN"),
    ("Write a professional email", "IN_AADHAAR", "MASK"),
    ("Draft an email to HR", "PERSON", "RETAIN"),
    ("Draft an email to HR", "EMAIL_ADDRESS", "RETAIN"),
    ("Draft an email to HR", "CREDIT_CARD", "MASK"),

    # Explicit instructions
    ("Summarise and include the phone number", "PHONE_NUMBER", "RETAIN"),
    ("Summarise and include the email address", "EMAIL_ADDRESS", "RETAIN"),
    ("Summarise and include the PAN number", "IN_PAN", "RETAIN"),
    ("Extract and list the Aadhaar number", "IN_AADHAAR", "RETAIN"),
    ("Include the person's name in the report", "PERSON", "RETAIN"),
    ("Include the delivery address", "ADDRESS", "RETAIN"),

    # General tasks
    ("Prepare a general report", "PHONE_NUMBER", "MASK"),
    ("Prepare a general report", "EMAIL_ADDRESS", "MASK"),
    ("Prepare a general report", "IN_AADHAAR", "MASK"),
    ("Prepare a general report", "CREDIT_CARD", "MASK"),
    ("Prepare a general report", "PERSON", "MASK"),
    ("Prepare a general report", "DATE_TIME", "MASK"),
]

columns = [
    "task_description",
    "entity_type",
    "expected_decision"
]

df = pd.DataFrame(data, columns=columns)

df.to_csv(
    "dataset/ml_training_dataset.csv",
    index=False
)

print("Dataset generated successfully!")
print("Total records:", len(df))
print("\nClass distribution:")
print(df["expected_decision"].value_counts())
