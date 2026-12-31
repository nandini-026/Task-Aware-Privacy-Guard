import re
import os
import fitz
import cv2
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

from PIL import Image
from docx import Document
from pii_detector import detect_pii


def extract_text(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".txt":
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    elif ext == ".pdf":
        doc = fitz.open(file_path)
        text = ""

        for page in doc:
            page_text = page.get_text()

            if len(page_text.strip()) < 20:
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                img = Image.frombytes(
                    "RGB", [pix.width, pix.height], pix.samples
                )
                page_text = pytesseract.image_to_string(img)

            text += page_text + "\n"

        return text

    elif ext == ".docx":
        doc = Document(file_path)
        text = "\n".join(p.text for p in doc.paragraphs)

        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " ".join(cell.text for cell in row.cells)

        return text

    elif ext in [".jpg", ".jpeg", ".png"]:
        img = cv2.imread(file_path)

        # Enlarge image
        img = cv2.resize(img, None, fx=3, fy=3,
                     interpolation=cv2.INTER_CUBIC)

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Improve text contrast
        gray = cv2.threshold(
            gray, 0, 255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )[1]

        text = pytesseract.image_to_string(
            gray, config="--psm 6"
        )

        text = re.sub(r"(?m)^[^\w]*", "", text)

        return text

    else:
        raise ValueError("Unsupported file format")




def detect_faces(file_path):

    print("\nDEBUG: YuNet face detection started")
    print("File:", file_path)

    image = cv2.imread(file_path)

    if image is None:
        print("ERROR: Image could not be loaded")
        return []

    height, width = image.shape[:2]

    model_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "face_detection_yunet_2026may.onnx"
    )

    if not os.path.isfile(model_path):
        raise FileNotFoundError(
            f"YuNet model not found: {model_path}"
        )

    detector = cv2.FaceDetectorYN.create(
        model_path,
        "",
        (width, height),
        0.7,
        0.3,
        5000
    )

    _, faces = detector.detect(image)

    detected_faces = []

    if faces is not None:
        for face in faces:

            x, y, w, h = face[:4]

            x1 = max(0, int(x))
            y1 = max(0, int(y))
            x2 = min(width, int(x + w))
            y2 = min(height, int(y + h))

            if x2 > x1 and y2 > y1:
                detected_faces.append({
                    "x": x1,
                    "y": y1,
                    "width": x2 - x1,
                    "height": y2 - y1
                })

    print("Faces found:", len(detected_faces))
    print("Bounding boxes:", detected_faces)

    return detected_faces
