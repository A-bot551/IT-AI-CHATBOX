
from pathlib import Path
from pypdf import PdfReader

KNOWLEDGE_DIR = Path("knowledge")


def load_knowledge():
    """Load text and PDF documents from the knowledge folder."""

    KNOWLEDGE_DIR.mkdir(exist_ok=True)

    documents = []

    for file_path in KNOWLEDGE_DIR.iterdir():

        try:
            if file_path.suffix.lower() == ".txt":
                content = file_path.read_text(encoding="utf-8")

            elif file_path.suffix.lower() == ".pdf":
                reader = PdfReader(str(file_path))
                content = "\n".join(
                    page.extract_text() or ""
                    for page in reader.pages
                )

            else:
                continue

            if content.strip():
                documents.append(
                    f"Document: {file_path.name}\n{content}"
                )

        except Exception as error:
            print(f"Could not read {file_path.name}: {error}")

    return "\n\n".join(documents)
