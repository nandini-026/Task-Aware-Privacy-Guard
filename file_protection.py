from docx import Document
import os
import cv2
import pytesseract

from pytesseract import Output
from file_processor import detect_faces

from pipeline import analyse_text
from pii_detector import detect_pii
from verification import verify_protected_text
def detect_image_pii(text):
    """
    Detect PII in OCR text while filtering weak,
    isolated OCR-generated location predictions.
    """
    entities = detect_pii(text)
    validated_entities = []

    for item in entities:
        entity = item["entity"].strip()

        if item["type"] == "LOCATION":
            # OCR can interpret short random character sequences
            # as locations. Require stronger textual evidence.
            if len(entity) < 4:
                continue

            if not any(char.isalpha() for char in entity):
                continue

        validated_entities.append(item)

    return validated_entities

def protect_txt_file(file_path, task_description, output_path=None):
    """
    Protect a TXT file using the existing task-aware text pipeline.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith(".txt"):
        raise ValueError("Only TXT files are supported by this function")

    with open(file_path, "r", encoding="utf-8") as file:
        original_text = file.read()

    result = analyse_text(original_text, task_description)

    if output_path is None:
        name, ext = os.path.splitext(file_path)
        output_path = f"{name}_protected{ext}"

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(result["protected_text"])

    return {
        "input_file": file_path,
        "output_file": output_path,
        "protected_text": result["protected_text"],
        "entities": result["entities"],
        "decisions": result["decisions"],
        "verification": result["verification"]
    }

def protect_docx_file(file_path, task_description, output_path=None):
    """
    Apply task-aware PII protection to DOCX paragraphs and tables.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith(".docx"):
        raise ValueError("Only DOCX files are supported")

    doc = Document(file_path)

    if output_path is None:
        name, ext = os.path.splitext(file_path)
        output_path = f"{name}_protected{ext}"

    processed_results = []

    def protect_paragraph(paragraph):
        original_text = paragraph.text

        if not original_text.strip():
            return

        result = analyse_text(original_text, task_description)

        # Replace paragraph content with protected text.
        paragraph.text = result["protected_text"]

        processed_results.append({
            "original_text": original_text,
            "protected_text": result["protected_text"],
            "entities": result["entities"],
            "decisions": result["decisions"],
            "verification": result["verification"]
        })

    # Process normal paragraphs.
    for paragraph in doc.paragraphs:
        protect_paragraph(paragraph)

    # Process paragraphs inside tables.
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    protect_paragraph(paragraph)

    doc.save(output_path)

    return {
        "input_file": file_path,
        "output_file": output_path,
        "processed_paragraphs": len(processed_results),
        "results": processed_results
    }

def protect_pdf_file(file_path, task_description, output_path=None):
    """
    Apply task-aware PII redaction to a text-based PDF.
    """

    import fitz

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported")

    if output_path is None:
        name, ext = os.path.splitext(file_path)
        output_path = f"{name}_protected{ext}"

    doc = fitz.open(file_path)
    processed_results = []

    try:
        for page in doc:
            page_text = page.get_text()

            if not page_text.strip():
                continue

            result = analyse_text(page_text, task_description)

            for entity in result["decisions"]:
                if entity["action"] != "MASK":
                    continue

                search_text = entity["entity"]
                rectangles = page.search_for(search_text)

                for rect in rectangles:
                    page.add_redact_annot(
                        rect,
                        text=f"[{entity['type']}]",
                        fill=(0, 0, 0)
                    )

            processed_results.append({
                "text": page_text,
                "protected_text": result["protected_text"],
                "decisions": result["decisions"],
                "verification": result["verification"]
            })

            page.apply_redactions()

        doc.save(output_path, garbage=4, deflate=True)

    finally:
        doc.close()

    return {
        "input_file": file_path,
        "output_file": output_path,
        "processed_pages": len(processed_results),
        "results": processed_results
    }

def protect_image_file(file_path, task_description, output_path=None):
    """
    Apply task-aware PII masking and face blurring to an image.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith((".jpg", ".jpeg", ".png")):
        raise ValueError("Only JPG, JPEG and PNG files are supported")

    if output_path is None:
        name, ext = os.path.splitext(file_path)
        output_path = f"{name}_protected{ext}"

    image = cv2.imread(file_path)

    if image is None:
        raise ValueError("Unable to read image")

    # Preprocess image for OCR, using the same enlargement
    # approach as the existing file processor.
    scale = 3
    enlarged = cv2.resize(
        image,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC
    )

    gray = cv2.cvtColor(enlarged, cv2.COLOR_BGR2GRAY)

    gray = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]

    # Obtain individual OCR words and their coordinates.
    ocr_data = pytesseract.image_to_data(
        gray,
        config="--psm 6",
        output_type=Output.DICT
    )

    words = []

    for i, word in enumerate(ocr_data["text"]):
        word = word.strip()

        if not word:
            continue

        x = int(ocr_data["left"][i] / scale)
        y = int(ocr_data["top"][i] / scale)
        w = int(ocr_data["width"][i] / scale)
        h = int(ocr_data["height"][i] / scale)

        words.append({
            "text": word,
            "x": x,
            "y": y,
            "width": w,
            "height": h
        })

    # Reconstruct OCR text and maintain character-to-word mapping.
    ocr_text_parts = []
    word_spans = []
    position = 0

    for word in words:
        if ocr_text_parts:
            ocr_text_parts.append(" ")
            position += 1

        start = position
        ocr_text_parts.append(word["text"])
        position += len(word["text"])

        word_spans.append({
            "start": start,
            "end": position,
            "word": word
        })

    ocr_text = "".join(ocr_text_parts)

    # Run the existing task-aware text pipeline.
    result = analyse_text(ocr_text, task_description)

    masked_boxes = []

    for decision in result["decisions"]:
        if decision["action"] != "MASK":
            continue

        entity_start = decision["start"]
        entity_end = decision["end"]

        for span in word_spans:
            # Select OCR words overlapping the detected entity.
            if (
                span["start"] < entity_end
                and span["end"] > entity_start
            ):
                word = span["word"]

                x1 = max(0, word["x"])
                y1 = max(0, word["y"])
                x2 = min(image.shape[1], x1 + word["width"])
                y2 = min(image.shape[0], y1 + word["height"])

                if x2 > x1 and y2 > y1:
                    cv2.rectangle(
                        image,
                        (x1, y1),
                        (x2, y2),
                        (0, 0, 0),
                        -1
                    )

                    masked_boxes.append({
                        "x": x1,
                        "y": y1,
                        "width": x2 - x1,
                        "height": y2 - y1
                    })
        
   
    # Detect QR codes using 3x upscaled image.
    qr_detector = cv2.QRCodeDetector()

    qr_scale = 3

    enlarged_qr_image = cv2.resize(
        image,
        None,
        fx=qr_scale,
        fy=qr_scale,
        interpolation=cv2.INTER_CUBIC
    )

    qr_found, qr_points = qr_detector.detect(
        enlarged_qr_image
    )

    qr_masked_regions = []

    if qr_found and qr_points is not None:

        points = qr_points.reshape(-1, 2) / qr_scale

        x1 = max(0, int(points[:, 0].min()))
        y1 = max(0, int(points[:, 1].min()))
        x2 = min(
            image.shape[1],
            int(points[:, 0].max()) + 1
        )
        y2 = min(
            image.shape[0],
            int(points[:, 1].max()) + 1
        )

        if x2 > x1 and y2 > y1:

            cv2.rectangle(
                image,
                (x1, y1),
                (x2, y2),
                (0, 0, 0),
                -1
            )

            qr_masked_regions.append({
                "x": x1,
                "y": y1,
                "width": x2 - x1,
                "height": y2 - y1
            })

    print("QR codes masked:", len(qr_masked_regions))


    # Detect faces using the existing face detector.
    faces = detect_faces(file_path)

    # Blur each detected face in the image being protected.
    for face in faces:
        x = face["x"]
        y = face["y"]
        w = face["width"]
        h = face["height"]

        roi = image[y:y+h, x:x+w]

        if roi.size > 0:
            blurred = cv2.GaussianBlur(
                roi,
                (99, 99),
                30
            )

            image[y:y+h, x:x+w] = blurred

    # Save the protected image.
    success = cv2.imwrite(output_path, image)

    # Verify the actual protected image
    protected_image = cv2.imread(output_path)

    if protected_image is None:
       raise RuntimeError("Could not read the protected image for verification.")

    # Extract text again using OCR
    protected_gray = cv2.cvtColor(protected_image, cv2.COLOR_BGR2GRAY)

    final_ocr_text = pytesseract.image_to_string(
       protected_gray,
       config="--psm 6"
    )

    
    # Detect PII remaining in the protected image.
    verification = verify_protected_text(
        final_ocr_text,
        detect_image_pii,
        result["decisions"]
    )

    # Record entities originally retained by task-aware decisions.
    verification["originally_retained_entities"] = [
        {
            "entity": item["entity"],
            "type": item["type"]
        }
        for item in result["decisions"]
        if item["action"] == "RETAIN"
    ]


    print("\nFINAL IMAGE VERIFICATION")
    print("Residual PII:", verification["residual_count"])
    print("Residual entities:", verification["residual_entities"])
    print("Intentionally retained:", verification["intentionally_retained_count"])
    
    if not success:
        raise IOError("Could not save protected image")

    return {
        "input_file": file_path,
        "output_file": output_path,
        "ocr_text": ocr_text,
        "entities": result["entities"],
        "decisions": result["decisions"],
        "masked_regions": masked_boxes,
        "qr_masked_regions": qr_masked_regions,
        "faces_detected": len(faces),
        "verification": verification,
        "final_ocr_text": final_ocr_text
    }

    