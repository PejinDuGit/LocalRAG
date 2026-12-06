from pathlib import Path

import ollama
import psycopg

DB = "postgresql://postgres:Sunday6^@localhost:5433/ragdb"
MODEL = "embeddinggemma"

path = Path("document.txt")
text = path.read_text(encoding="utf-8-sig")

if not text.strip():
    raise ValueError("The document is empty.")

# 1,000-character chunks with 150 characters of overlap.
chunks = [
    text[start:start + 1000]
    for start in range(0, len(text), 850)
    if text[start:start + 1000].strip()
]

print(f"Found {len(chunks)} chunks.", flush=True)

with psycopg.connect(DB) as conn:
    # Re-running replaces this document's previous chunks.
    conn.execute(
        "DELETE FROM document_chunks WHERE document_name = %s",
        (path.name,),
    )

    for index, chunk in enumerate(chunks):
        print(
            f"Embedding chunk {index + 1}/{len(chunks)}...",
            flush=True,
        )

        result = ollama.embed(model=MODEL, input=chunk)
        vector = result["embeddings"][0]

        conn.execute(
            """
            INSERT INTO document_chunks
                (document_name, chunk_index, content, embedding)
            VALUES (%s, %s, %s, %s::vector)
            """,
            (path.name, index, chunk, str(vector)),
        )

print("Done! Document saved to PostgreSQL.")