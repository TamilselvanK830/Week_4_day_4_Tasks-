
import pymupdf
import os
import re


def read_resume(path):

    text = ""

    # Read PDF
    if path.lower().endswith(".pdf"):

        doc = pymupdf.open(path)

        for page in doc:
            text += page.get_text() + "\n"

        doc.close()

    # Read TXT
    elif path.lower().endswith(".txt"):

        with open(path, "r", encoding="utf-8") as file:
            text = file.read()

    else:
        raise ValueError("Unsupported file format")

    # Remove page number lines
    text = re.sub(
        r"(?im)^\s*(page\s*)?\d+\s*$",
        "",
        text
    )

    # Remove repeated spaces and blank lines
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# Resume folder
folder = "data/resumes"

print("=" * 60)
print("AI RESUME ANALYZER - RESUME INPUT REPORT")
print("=" * 60)

for filename in sorted(os.listdir(folder)):

    path = os.path.join(folder, filename)

    try:
        resume_text = read_resume(path)

        if not resume_text:
            print(f"{filename}: Error - no text found (empty or scanned PDF)")
            continue

        characters = len(resume_text)

        # Approximate token count
        tokens = len(resume_text.split())

        print(f"{filename}: {characters} characters, {tokens} tokens")

    except Exception as error:
        print(f"{filename}: Error - {error}")

print("=" * 60)
print("Resume processing completed!")
