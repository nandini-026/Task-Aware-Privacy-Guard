
from PIL import Image, ImageOps
from io import BytesIO
import fitz
from docx import Document


from PIL import Image, ImageOps
from io import BytesIO
import fitz
from docx import Document

import streamlit as st
import pandas as pd
import tempfile

SAMPLE_TEXT = (
    "My name is Priya Sharma. "
    "My email is priya@example.com and "
    "my phone number is 9876543210."
)

SAMPLE_TASK = "Extract the customer's name."


def load_sample():

    st.session_state.input_text = SAMPLE_TEXT
    st.session_state.input_task = SAMPLE_TASK
    st.session_state.results = None


def clear_inputs():

    st.session_state.input_text = ""
    st.session_state.input_task = ""
    st.session_state.results = None


def render_results(text, entities, decisions,
                   protected_text, verification):

    st.divider()
    st.header("Privacy Analysis Results")

    st.success(
    "Live backend analysis completed using the hybrid privacy-protection pipeline."
)

    total = len(entities)

    retained = sum(
        d["decision"] == "Retained" for d in decisions
    )

    protected = sum(
        d["decision"] == "Protected" for d in decisions
    )

    rate = protected / total * 100 if total else 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Detected Entities", total)
    c2.metric("Retained", retained)
    c3.metric("Protected", protected)
    c4.metric("Protection Rate", f"{rate:.0f}%")

    st.caption(
        "Protection rate is the percentage of detected "
        "entities marked for protection, not model accuracy."
    )

    st.divider()
    st.subheader("Text Comparison")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):
            st.markdown("#### Original Text")
            st.text(text)

    with col2:

        with st.container(border=True):
            st.markdown("#### Protected Text")
            st.text(protected_text)

    st.divider()

    st.subheader("Detected Sensitive Information")

    if entities:

        st.dataframe(
            pd.DataFrame(entities),
            hide_index=True,
            use_container_width=True
        )

    else:
        st.info("No sensitive entities detected.")

    st.subheader("Task Relevance and Protection Decisions")

    if decisions:

        decision_df = pd.DataFrame(decisions)

        st.dataframe(
            decision_df[
                ["entity", "type", "decision", "reason"]
            ],
            hide_index=True,
            use_container_width=True
        )

    st.divider()
    st.subheader("Entity Distribution")

    chart_data = pd.DataFrame({
        "Decision": ["Retained", "Protected"],
        "Count": [retained, protected]
    })

    st.bar_chart(
        chart_data,
        x="Decision",
        y="Count",
        color="#8A76AB"
    )

    st.divider()
    st.subheader("Leakage Verification")

    with st.container(border=True):

        if verification["status"] == "Passed":

            st.success(
                "Verification completed: no detectable residual PII found."
            )

        else:

            st.error(
                "Potential residual leakage detected."
            )

        st.write(verification["message"])

        st.metric(
            "Residual Sensitive Entities",
            len(verification["residual_entities"])
        )

        if verification["residual_entities"]:

            st.dataframe(
                pd.DataFrame(
                    verification["residual_entities"]
                ),
                hide_index=True
            )

    st.download_button(
        label="Download Protected Text",
        data=protected_text,
        file_name="protected_text.txt",
        mime="text/plain",
        use_container_width=True
    )



def render_file_workspace(mode):

    st.subheader(f"{mode} Privacy Analysis")

    st.info(
        "Prototype mode. Use synthetic files only. "
        "Automatic detection and protection are pending."
    )

    if mode == "Image":

        uploaded = st.file_uploader(
            "Upload an image",
            type=["jpg", "jpeg", "png"],
            key="image_upload"
        )

    else:

        uploaded = st.file_uploader(
            "Upload a document",
            type=["pdf", "docx"],
            key="document_upload"
        )

    task = st.text_area(
        "Describe your task",
        placeholder="Example: Extract only the customer's name.",
        height=100,
        key=f"{mode}_task"
    )

    valid = False

    if uploaded is not None:

        data = uploaded.getvalue()

        try:

            if mode == "Image":

                image = Image.open(BytesIO(data))
                image = ImageOps.exif_transpose(image)
                image.load()

                st.subheader("Original Image")

                left, right = st.columns([2, 1])

                with left:
                    st.image(
                        image,
                        use_container_width=True
                    )

                with right:
                    st.markdown("#### File Details")
                    st.write("Filename:", uploaded.name)
                    st.write("Width:", image.width, "pixels")
                    st.write("Height:", image.height, "pixels")
                    st.write(
                        "File size:",
                        round(len(data) / 1024, 2),
                        "KB"
                    )

                valid = True

            elif uploaded.name.lower().endswith(".pdf"):

                with fitz.open(
                    stream=data,
                    filetype="pdf"
                ) as pdf:

                    st.metric("Total Pages", len(pdf))

                    if len(pdf) > 0:

                        page = pdf[0]
                        pix = page.get_pixmap()

                        st.subheader("First Page Preview")

                        st.image(
                            pix.tobytes("png"),
                            use_container_width=True
                        )

                        valid = True

            elif uploaded.name.lower().endswith(".docx"):

                doc = Document(BytesIO(data))

                extracted = "\n".join(
                    p.text for p in doc.paragraphs
                )

                st.subheader("Document Text Preview")

                st.text(
                    extracted or "No paragraph text found."
                )

                valid = True

        except Exception:

            st.error(
                "Unable to read this file. "
                "Please upload a valid file."
            )

    if st.button(
        "Analyse & Protect",
        type="primary",
        use_container_width=True,
        key=f"{mode}_analyse"
    ):

        if uploaded is None:

            st.warning("Please upload a file.")

        elif not valid:

            st.warning("Please upload a valid file.")

        elif not task.strip():

            st.warning("Please enter a task description.")

        else:

            st.success("File and task received successfully.")

            st.subheader("Processing Pipeline")

            stages = [
                "Input Processing",
                "Sensitive Information Detection",
                "Task Relevance Analysis",
                "Selective Protection",
                "Residual Leakage Verification"
            ]

            for stage in stages:

                st.write(f"{stage} - Pending")

            st.divider()

            st.subheader("Protection Results")

            col1, col2 = st.columns(2)

            with col1:

                with st.container(border=True):

                    st.markdown("#### Original Input")

                    if mode == "Image":
                        st.image(
                            image,
                            use_container_width=True
                        )
                    else:
                        st.write(uploaded.name)

            with col2:

                with st.container(border=True):

                    st.markdown("#### Protected Output")

                    st.info(
                       "Enter synthetic text and describe the task. "
                       "The system will detect PII, apply hybrid "
                       "relevance analysis, protect unnecessary information "
                       "and verify the output."
                    )

            st.subheader("Leakage Verification")

            st.info(
                "Verification pending. "
                "No privacy guarantee is available yet."
            )



def render_file_workspace(mode):
    if mode == "Document":
        render_document_workspace()
        return

    if mode == "Image":
        render_image_workspace()
        return


    st.subheader(f"{mode} Privacy Analysis")

    st.info(
        "Prototype mode. Use synthetic files only. "
        "Automatic detection and protection are pending."
    )

    if mode == "Image":

        uploaded = st.file_uploader(
            "Upload an image",
            type=["jpg", "jpeg", "png"],
            key="image_upload"
        )

    else:

        uploaded = st.file_uploader(
            "Upload a document",
            type=["pdf", "docx"],
            key="document_upload"
        )

    task = st.text_area(
        "Describe your task",
        placeholder="Example: Extract only the customer's name.",
        height=100,
        key=f"{mode}_task"
    )

    valid = False

    if uploaded is not None:

        data = uploaded.getvalue()

        try:

            if mode == "Image":

                image = Image.open(BytesIO(data))
                image = ImageOps.exif_transpose(image)
                image.load()

                st.subheader("Original Image")

                left, right = st.columns([2, 1])

                with left:
                    st.image(
                        image,
                        use_container_width=True
                    )

                with right:
                    st.markdown("#### File Details")
                    st.write("Filename:", uploaded.name)
                    st.write("Width:", image.width, "pixels")
                    st.write("Height:", image.height, "pixels")
                    st.write(
                        "File size:",
                        round(len(data) / 1024, 2),
                        "KB"
                    )

                valid = True

            elif uploaded.name.lower().endswith(".pdf"):

                with fitz.open(
                    stream=data,
                    filetype="pdf"
                ) as pdf:

                    st.metric("Total Pages", len(pdf))

                    if len(pdf) > 0:

                        page = pdf[0]
                        pix = page.get_pixmap()

                        st.subheader("First Page Preview")

                        st.image(
                            pix.tobytes("png"),
                            use_container_width=True
                        )

                        valid = True

            elif uploaded.name.lower().endswith(".docx"):

                doc = Document(BytesIO(data))

                extracted = "\n".join(
                    p.text for p in doc.paragraphs
                )

                st.subheader("Document Text Preview")

                st.text(
                    extracted or "No paragraph text found."
                )

                valid = True

        except Exception:

            st.error(
                "Unable to read this file. "
                "Please upload a valid file."
            )

    if st.button(
        "Analyse & Protect",
        type="primary",
        use_container_width=True,
        key=f"{mode}_analyse"
    ):

        if uploaded is None:

            st.warning("Please upload a file.")

        elif not valid:

            st.warning("Please upload a valid file.")

        elif not task.strip():

            st.warning("Please enter a task description.")

        else:

            st.success("File and task received successfully.")

            st.subheader("Processing Pipeline")

            stages = [
                "Input Processing",
                "Sensitive Information Detection",
                "Task Relevance Analysis",
                "Selective Protection",
                "Residual Leakage Verification"
            ]

            for stage in stages:

                st.write(f"{stage} - Pending")

            st.divider()

            st.subheader("Protection Results")

            col1, col2 = st.columns(2)

            with col1:

                with st.container(border=True):

                    st.markdown("#### Original Input")

                    if mode == "Image":
                        st.image(
                            image,
                            use_container_width=True
                        )
                    else:
                        st.write(uploaded.name)

            with col2:

                with st.container(border=True):

                    st.markdown("#### Protected Output")

                    st.info(
                        "Protected output will appear here "
                        "after backend integration."
                    )

            st.subheader("Leakage Verification")

            st.info(
                "Verification pending. "
                "No privacy guarantee is available yet."
            )


def render_interface(analyse_text):

    st.markdown("""
    <style>

    .stApp {
        background:
            radial-gradient(
                ellipse at 10% 10%,
                #28263b66,
                transparent 50%
            ),
            radial-gradient(
                ellipse at 90% 80%,
                #24304c55,
                transparent 50%
            ),
            #10121F;
    }

    .block-container {
        padding-top: 3rem;
        max-width: 1200px;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg, #181A2B, #1C1B30
        );
        border-right: 1px solid #34344B;
    }

    h1, h2, h3, h4 {
        color: #E0DDEB !important;
    }

    .hero {
        background: linear-gradient(
            120deg, #22283D, #30283F
        );
        padding: 30px;
        border-radius: 16px;
        border: 1px solid #444158;
        margin-bottom: 25px;
    }

    .hero h1 {
        font-size: 34px;
        margin-bottom: 10px;
    }

    .hero p {
        color: #B4A9D0;
    }

    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(
            110deg, #414D76, #65547F
        );
        color: #F5F3FF;
        border: 1px solid #65547F;
        border-radius: 9px;
        padding: 10px;
        font-weight: 600;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: linear-gradient(
            110deg, #505C85, #79688F
        );
        color: white;
    }

    [data-testid="stMetric"] {
        background: #1C1B30;
        border: 1px solid #34344B;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        color: #B4A9D0;
    }

    .feature-card {
        background: #1C1B30;
        padding: 22px;
        border-radius: 12px;
        border: 1px solid #34344B;
        min-height: 150px;
    }

    .feature-card h4 {
        color: #B4A9D0 !important;
    }

    </style>
    """, unsafe_allow_html=True)

    if "results" not in st.session_state:
        st.session_state.results = None

    with st.sidebar:

        st.title("Privacy Guard")
        st.caption("Task-Aware Data Protection")

        st.divider()

        st.subheader("Processing Pipeline")

        st.write("01. Sensitive Information Detection")
        st.write("02. Task Relevance Analysis")
        st.write("03. Privacy Protection")
        st.write("04. Leakage Verification")

        st.divider()

        st.subheader("Quick Actions")

        st.button(
            "Load Sample Data",
            on_click=load_sample,
            use_container_width=True
        )

        st.button(
            "Clear Inputs",
            on_click=clear_inputs,
            use_container_width=True
        )

        st.divider()

        st.caption("AIML Mini Project")
        st.caption("Prototype v0.2")
        st.caption("Backend integration pending")

    st.markdown("""
    <div class="hero">
        <h1>Task-Aware Privacy Guard</h1>
        <p>
            Protect what is sensitive.
            Preserve what is relevant.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Privacy Analysis Workspace")

    mode = st.radio(
        "Select Input Type",
        ["Image", "Document", "Text"],
        horizontal=True
    )

    st.divider()

    if mode != "Text":

        st.session_state.results = None
        render_file_workspace(mode)
        return




    st.info(
        "Prototype mode: Click Load Sample Data "
        "in the sidebar to test the results dashboard. "
        "Do not enter real sensitive information."
    )

    with st.container(border=True):

        st.markdown("#### 01 | Input Text")

        text = st.text_area(
            "Enter your text",
            placeholder="Enter synthetic sample text...",
            height=200,
            key="input_text",
            on_change=lambda: st.session_state.update(results=None)
        )

        st.markdown("#### 02 | Task Description")

        task = st.text_area(
            "Describe your task",
            placeholder="Example: Extract the customer's name",
            height=100,
            key="input_task",
            on_change=lambda: st.session_state.update(results=None)
        )

        analyse = st.button(
            "Analyse & Protect",
            type="primary",
            use_container_width=True
        )

        if analyse:

            st.session_state.results = None

            if not text.strip() or not task.strip():

                st.warning("Please enter both required fields.")

            else:

                try:
                    with st.spinner("Detecting, protecting and verifying..."):
                       st.session_state.results = analyse_text(text, task)

                except Exception as e:
                    st.error(f"Analysis failed: {e}")

    if st.session_state.results is not None:

        original_text, entities, decisions, protected_text, verification = (
          st.session_state.results
        )

        render_results(
           original_text,
           entities,
           decisions,
           protected_text,
           verification
        )

    st.divider()
    st.subheader("How It Works")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("""
        <div class="feature-card">
            <h4>01. Detect</h4>
            Identify sensitive information using
            NER and pattern recognition.
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="feature-card">
            <h4>02. Protect</h4>
            Protect sensitive information based
            on its relevance to the user task.
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown("""
        <div class="feature-card">
            <h4>03. Verify</h4>
            Reanalyse the protected output to
            identify residual privacy leakage.
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.caption("Task-Aware Privacy Guard | AIML Mini Project")



def create_sample_image():

    from PIL import Image, ImageDraw, ImageFont

    image = Image.new("RGB", (800, 500), "#E5E5EF")
    draw = ImageDraw.Draw(image)

    title_font = ImageFont.load_default(size=30)
    font = ImageFont.load_default(size=24)

    draw.rectangle((0, 0, 800, 80), fill="#555A7C")

    draw.text(
        (35, 22),
        "SAMPLE STUDENT CARD",
        fill="white",
        font=title_font
    )

    draw.rectangle(
        (35, 120, 235, 360),
        fill="#B9B8CA"
    )

    draw.ellipse(
        (90, 145, 180, 235),
        fill="#77778D"
    )

    draw.rounded_rectangle(
        (60, 250, 210, 350),
        radius=40,
        fill="#77778D"
    )

    entities = []

    fields = [
        ("Name", "Priya Sharma", "PERSON", 120),
        ("Email", "priya@example.com", "EMAIL_ADDRESS", 210),
        ("Phone", "9876543210", "PHONE_NUMBER", 300)
    ]

    for label, value, kind, y in fields:

        draw.text(
            (280, y), label,
            fill="#555568", font=font
        )

        position = (280, y + 35)

        draw.text(
            position, value,
            fill="#252238", font=font
        )

        box = draw.textbbox(
            position, value, font=font
        )

        entities.append({
            "entity": value,
            "type": kind,
            "source": "image",
            "bbox": list(box)
        })

    entities.append({
        "entity": "Illustrated face",
        "type": "FACE",
        "source": "image",
        "bbox": [35, 120, 235, 360]
    })

    draw.text(
        (35, 440),
        "SYNTHETIC SAMPLE - NOT A REAL ID",
        fill="#555568",
        font=font
    )

    return image, entities



def render_image_workspace():

    from PIL import Image, ImageOps
    from io import BytesIO
    import tempfile
    import os

    from file_protection import protect_image_file

    st.subheader("Image Privacy Analysis")

    st.info(
        "Image processing uses OCR, task-aware PII protection, "
        "face detection and residual text verification. "
        "Use synthetic images for testing."
    )

    mode = st.radio(
        "Choose image source",
        ["Sample Image", "Upload Image"],
        horizontal=True,
        key="image_source_mode"
    )

    image = None
    image_bytes = None
    filename = "sample_image.png"

    if mode == "Sample Image":
        image, _ = create_sample_image()

        buffer = BytesIO()
        image.save(buffer, format="PNG")
        image_bytes = buffer.getvalue()

    else:
        uploaded = st.file_uploader(
            "Upload your image",
            type=["jpg", "jpeg", "png"],
            key="new_image_upload"
        )

        if uploaded is not None:
            try:
                image_bytes = uploaded.getvalue()
                filename = uploaded.name

                image = Image.open(
                    BytesIO(image_bytes)
                )

                image = ImageOps.exif_transpose(
                    image
                ).convert("RGB")

                image.load()

            except Exception as e:
                st.error(f"Unable to read this image: {e}")
                return

    if image is None:
        st.info("Choose or upload an image to begin.")
        return

    col1, col2 = st.columns([2, 1])

    with col1:
        st.image(
            image,
            caption="Original Image",
            width="stretch"
        )

    with col2:
        st.markdown("#### Image Details")
        st.write("Width:", image.width, "px")
        st.write("Height:", image.height, "px")
        st.write("Format:", image.mode)

    task = st.text_area(
        "Describe your task",
        value=(
            "Extract the student's name."
            if mode == "Sample Image" else ""
        ),
        height=100,
        key="image_task_" + mode
    )

    analyse = st.button(
        "Analyse & Protect",
        type="primary",
        width="stretch",
        key="new_image_analyse"
    )

    if not analyse:
        return

    if not task.strip():
        st.warning("Please enter a task description.")
        return

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            input_path = os.path.join(
                temp_dir, filename
            )

            output_path = os.path.join(
                temp_dir, "protected_image.png"
            )

            with open(input_path, "wb") as f:
                f.write(image_bytes)

            with st.spinner(
                "Running OCR, PII detection, protection and verification..."
            ):
                result = protect_image_file(
                    input_path,
                    task,
                    output_path
                )

                protected_image = Image.open(
                    result["output_file"]
                ).convert("RGB")

                protected_image.load()

                protected_bytes = protected_image.copy()

            decisions = []

            for item in result["decisions"]:
                decisions.append({
                    "entity": item["entity"],
                    "type": item["type"],
                    "decision": (
                        "Retained"
                        if item["action"] == "RETAIN"
                        else "Protected"
                    ),
                    "reason": item["reason"],
                    "decision_method": item.get(
                        "decision_method", "N/A"
                    )
                })

            total = len(decisions)

            retained = sum(
                item["decision"] == "Retained"
                for item in decisions
            )

            protected_count = total - retained

            st.divider()
            st.header("Image Privacy Analysis Results")

            st.success(
                "Image processed using the actual backend pipeline."
            )

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Detected Entities", total)
            c2.metric("Retained", retained)
            c3.metric("Protected", protected_count)

            c4.metric(
                "Protection Rate",
                f"{protected_count / total * 100:.1f}%"
                if total else "0%"
            )

            st.subheader("OCR Extracted Text")
            st.text(result["ocr_text"] or "No text detected.")

            st.subheader("Image Comparison")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### Original Image")
                st.image(image, width="stretch")

            with col2:
                st.markdown("#### Protected Image")
                st.image(
                    protected_bytes,
                    width="stretch"
                )

            st.subheader("Protection Decisions")

            if decisions:
                df = pd.DataFrame(decisions)

                st.dataframe(
                    df,
                    hide_index=True,
                    width="stretch"
                )
            else:
                st.info("No PII entities were detected.")

            st.write(
                "Detected faces:",
                result["faces_detected"]
            )

            st.write(
                "Text regions masked:",
                len(result["masked_regions"])
            )

            st.subheader("Residual Leakage Verification")

            verification = result["verification"]

            if verification["verification_status"] == (
                "NO_DETECTABLE_RESIDUAL_PII"
            ):
                st.success(
                    "No detectable residual text PII found."
                )
            else:
                st.error(
                    "Potential residual text PII detected."
                )

            st.write(
                "Residual entities:",
                verification["residual_count"]
            )

            if verification["residual_entities"]:
                st.dataframe(
                    pd.DataFrame(
                        verification["residual_entities"]
                    ),
                    hide_index=True,
                    width="stretch"
                )

            st.caption(
                "Verification covers detectable residual text PII. "
                "Face-blur effectiveness is not independently verified."
            )

            st.download_button(
                "Download Protected Image",
                data=protected_bytes_to_png(protected_bytes),
                file_name="protected_image.png",
                mime="image/png",
                width="stretch"
            )

    except Exception as e:
        st.error(f"Image protection failed: {e}")


def protected_bytes_to_png(image):
    from io import BytesIO

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()



def create_sample_document():

    pdf = fitz.open()

    page = pdf.new_page()

    page.insert_text(
        (60, 70),
        "SAMPLE STUDENT INFORMATION",
        fontsize=20
    )

    sample_text = (
        "Name: Priya Sharma\n"
        "Email: priya@example.com\n"
        "Phone: 9876543210\n"
        "Department: Artificial Intelligence\n"
        "Semester: 5"
    )

    page.insert_text(
        (60, 130),
        sample_text,
        fontsize=14
    )

    page.insert_text(
        (60, 350),
        "SYNTHETIC DOCUMENT - FOR TESTING ONLY",
        fontsize=12
    )

    data = pdf.tobytes()
    pdf.close()

    return data



def render_document_workspace():

    import tempfile
    import os
    from io import BytesIO
    from file_protection import (
        protect_txt_file,
        protect_docx_file,
        protect_pdf_file
    )

    st.subheader("Document Privacy Analysis")

    st.info(
        "Upload TXT, DOCX or text-based PDF documents. "
        "Use synthetic data for testing."
    )

    mode = st.radio(
        "Choose document source",
        ["Sample Document", "Upload Document"],
        horizontal=True,
        key="document_source_mode"
    )

    data = None
    filename = ""

    if mode == "Sample Document":
        data = create_sample_document()
        filename = "sample_document.pdf"

    else:
        uploaded = st.file_uploader(
            "Upload your document",
            type=["txt", "pdf", "docx"],
            key="document_dashboard_upload"
        )

        if uploaded is not None:
            data = uploaded.getvalue()
            filename = uploaded.name

    if data is None:
        st.info("Choose a sample or upload a document to begin.")
        return

    task = st.text_area(
        "Describe your task",
        value=(
            "Extract the student's name."
            if mode == "Sample Document" else ""
        ),
        height=100,
        key="document_task_" + mode
    )

    analyse = st.button(
        "Analyse & Protect",
        type="primary",
        width="stretch",
        key="document_dashboard_analyse"
    )

    if not analyse:
        return

    if not task.strip():
        st.warning("Please enter a task description.")
        return

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            input_path = os.path.join(temp_dir, filename)
            output_path = os.path.join(
                temp_dir,
                "protected_" + filename
            )

            with open(input_path, "wb") as file:
                file.write(data)

            with st.spinner(
                "Running detection, task relevance, protection and verification..."
            ):

                extension = os.path.splitext(filename)[1].lower()

                if extension == ".txt":
                    result = protect_txt_file(
                        input_path, task, output_path
                    )

                    protected_content = result["protected_text"]

                    verification = result["verification"]
                    decisions = result["decisions"]
                    entities = result["entities"]

                elif extension == ".docx":
                    result = protect_docx_file(
                        input_path, task, output_path
                    )

                    protected_content = None
                    verification = None
                    decisions = []
                    entities = []

                    for paragraph_result in result["results"]:
                        decisions.extend(
                            paragraph_result["decisions"]
                        )
                        entities.extend(
                            paragraph_result["entities"]
                        )

                elif extension == ".pdf":
                    result = protect_pdf_file(
                        input_path, task, output_path
                    )

                    protected_content = None
                    verification = None
                    decisions = []
                    entities = []

                    for page_result in result["results"]:
                        decisions.extend(
                            page_result["decisions"]
                        )
                        verification = page_result["verification"]

                else:
                    st.error("Unsupported document format.")
                    return

            with open(output_path, "rb") as file:
                protected_bytes = file.read()

            st.divider()
            st.header("Document Privacy Analysis Results")

            st.success(
                "Document processed using the actual backend pipeline."
            )

            total = len(decisions)
            retained = sum(
                item["action"] == "RETAIN"
                for item in decisions
            )
            protected_count = total - retained

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Detected Entities", len(entities))
            c2.metric("Retained", retained)
            c3.metric("Protected", protected_count)
            c4.metric(
                "Protection Rate",
                f"{protected_count / total * 100:.1f}%"
                if total else "0%"
            )

            st.subheader("Protection Decisions")

            if decisions:
                display_decisions = []

                for item in decisions:
                    display_decisions.append({
                        "Entity": item["entity"],
                        "Type": item["type"],
                        "Decision": item["action"],
                        "Reason": item.get("reason", "")
                    })

                st.dataframe(
                    pd.DataFrame(display_decisions),
                    hide_index=True,
                    width="stretch"
                )
            else:
                st.info("No PII entities detected.")

            if extension == ".txt":
                st.subheader("Text Comparison")

                left, right = st.columns(2)

                with left:
                    st.markdown("#### Original Text")
                    st.text(data.decode("utf-8"))

                with right:
                    st.markdown("#### Protected Text")
                    st.text(protected_content)

            elif extension == ".docx":
                st.write(
                    "Processed paragraphs:",
                    result["processed_paragraphs"]
                )

            elif extension == ".pdf":
                st.write(
                    "Processed pages:",
                    result["processed_pages"]
                )

            if extension in [".txt", ".pdf"]:
                st.subheader("Residual Leakage Verification")

                if verification:
                    if verification["verification_status"] == (
                        "NO_DETECTABLE_RESIDUAL_PII"
                    ):
                        st.success(
                            "No detectable residual PII found."
                        )
                    else:
                        st.warning(
                            "Potential residual PII detected."
                        )

                    st.write(
                        "Residual entities:",
                        verification["residual_count"]
                    )

                    if verification["residual_entities"]:
                        st.dataframe(
                            pd.DataFrame(
                                verification["residual_entities"]
                            ),
                            hide_index=True,
                            width="stretch"
                        )

            elif extension == ".docx":
                st.info(
                    "Paragraph-level verification results are "
                    "available in the backend processing results."
                )

            st.download_button(
                "Download Protected Document",
                data=protected_bytes,
                file_name="protected_" + filename,
                mime={
                    ".txt": "text/plain",
                    ".pdf": "application/pdf",
                    ".docx": (
                        "application/vnd.openxmlformats-officedocument."
                        "wordprocessingml.document"
                    )
                }[extension],
                width="stretch"
            )

    except Exception as e:
        st.error(f"Document protection failed: {e}")
