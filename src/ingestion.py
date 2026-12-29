
import json
import re
from pathlib import Path


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_DIR = BASE_DIR / "data" / "company_policy"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

# Chunking configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


def clean_text(text):
    """Clean unnecessary whitespace while preserving policy structure."""

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove unwanted control characters
    text = re.sub(r"[^\S\n]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def get_metadata(filename):
    """Generate metadata based on the policy filename."""

    metadata = {
        "source": filename,
        "policy_type": "general",
        "country": "Not specified"
    }

    if "travel_policy_india" in filename:
        metadata["policy_type"] = "travel"
        metadata["country"] = "India"

    elif "travel_policy_us" in filename:
        metadata["policy_type"] = "travel"
        metadata["country"] = "USA"

    elif "airport" in filename:
        metadata["policy_type"] = "airport"

    elif "eligibility" in filename:
        metadata["policy_type"] = "eligibility"

    elif "expense" in filename:
        metadata["policy_type"] = "expense"

    elif "cancellation" in filename:
        metadata["policy_type"] = "cancellation"

    elif "approval" in filename:
        metadata["policy_type"] = "approval"

    return metadata


def load_documents():
    """Load all policy documents from the company_policy folder."""

    documents = []

    if not POLICY_DIR.exists():
        raise FileNotFoundError(
            f"Policy directory not found: {POLICY_DIR}"
        )

    files = sorted(POLICY_DIR.glob("*.txt"))

    if not files:
        raise FileNotFoundError("No policy documents found.")

    print("\nDOCUMENT INGESTION REPORT")
    print("-" * 65)
    print(f"{'Document':<35} {'Characters':>12} {'Status':>12}")
    print("-" * 65)

    for file_path in files:

        try:
            content = file_path.read_text(encoding="utf-8")
            content = clean_text(content)

            if not content:
                print(f"{file_path.name:<35} {0:>12} {'EMPTY':>12}")
                continue

            document = {
                "content": content,
                "metadata": get_metadata(file_path.name)
            }

            documents.append(document)

            print(
                f"{file_path.name:<35} "
                f"{len(content):>12} "
                f"{'LOADED':>12}"
            )

        except OSError as error:
            print(f"Could not read {file_path.name}: {error}")

    print("-" * 65)
    print(f"Total documents loaded: {len(documents)}")

    return documents


def split_into_chunks(text, chunk_size=CHUNK_SIZE,
                      overlap=CHUNK_OVERLAP):
    """Split text into overlapping character-based chunks."""

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    chunks = []
    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        # Prefer breaking at a paragraph or word boundary
        if end < len(text):
            boundary = text.rfind("\n", start, end)

            if boundary == -1 or boundary <= start:
                boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(start + 1, end - overlap)

    return chunks


def create_chunks(documents):
    """Create chunks and attach document metadata."""

    all_chunks = []

    for document in documents:

        content = document["content"]
        metadata = document["metadata"]

        text_chunks = split_into_chunks(content)

        for index, chunk in enumerate(text_chunks):

            chunk_data = {
                "chunk_id": (
                    f"{metadata['source']}_chunk_{index + 1}"
                ),
                "content": chunk,
                "metadata": {
                    **metadata,
                    "chunk_number": index + 1
                }
            }

            all_chunks.append(chunk_data)

    return all_chunks


def save_chunks(chunks):
    """Save processed chunks as JSON."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "policy_chunks.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            chunks,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nChunks saved to: {output_file}")
    print(f"Total chunks created: {len(chunks)}")


def main():

    documents = load_documents()

    if not documents:
        raise ValueError("No valid policy documents available.")

    chunks = create_chunks(documents)

    save_chunks(chunks)

    print("\nDOCUMENT PROCESSING COMPLETED!")


if __name__ == "__main__":
    main()
