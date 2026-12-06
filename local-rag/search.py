import ollama
import psycopg

# Use the same connection string as ingest.py.
DB = "postgresql://postgres:Sunday6^@localhost:15433/ragdb"

while True:
    question = input("\nQuestion (or exit): ").strip()

    if question.lower() == "exit":
        break
    if not question:
        continue

    result = ollama.embed(
        model="embeddinggemma",
        input=question,
    )
    vector = str(result["embeddings"][0])

    with psycopg.connect(DB) as conn:
        rows = conn.execute(
            """
            SELECT document_name, chunk_index, content,
                   1 - (embedding <=> %s::vector) AS similarity
            FROM document_chunks
            ORDER BY embedding <=> %s::vector
            LIMIT 3
            """,
            (vector, vector),
        ).fetchall()

    for name, index, content, similarity in rows:
        print(f"\n--- {name}, chunk {index} ---")
        print(f"Similarity: {similarity:.3f}")
        print(content)