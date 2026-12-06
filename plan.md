# Local RAG System — Project Plan

For current status, decisions and session notes, see [progress.md](progress.md).

## Goal

Build a system that answers questions about files on my computer, retrieves relevant passages from PostgreSQL with pgvector, and shows the sources used. Start with a small working prototype and expand it gradually.

## How it works

**Indexing:** Files → extract text → split into chunks → create embeddings → save text, metadata and vectors in PostgreSQL.

**Question answering:** Question → create embedding → search PostgreSQL → retrieve relevant text → send question and text to an LLM → answer with sources.

An agent with a search tool is optional. A straightforward application that runs these steps is enough for the first version.

## Suggested starting choices

- **Computer:** Windows, using PowerShell and VS Code.
- **Application:** Python, initially a command-line application.
- **Database:** PostgreSQL with pgvector, running in Docker.
- **First file type:** UTF-8 `.txt`; add PDF and Word after the basic flow works.
- **Models:** Choose one embedding model and one LLM. They can both run locally, or you can use hosted services. For a fully local setup, use a local model runtime such as Ollama and compatible models that fit your hardware.
- **Privacy:** A local database alone does not make the system fully local. Hosted embedding services receive the text being embedded; hosted LLMs receive the question and retrieved passages.

The exact models, model dimensions, packages, and commands will depend on the choices made. Confirm model compatibility and available hardware before implementation.

## Phase 1 — Prepare the environment

- [ ] Install Python, VS Code, Docker Desktop and a Git client if needed.
- [ ] Create a project directory and a Python virtual environment. Keep dependencies in a requirements file.
- [ ] Create a folder for a few sample documents. Begin with one small `.txt` file with content you know well.
- [ ] Choose whether the embedding model and LLM run locally or through a hosted API.
- [ ] If using local models, install a local model runtime and download an embedding model and an instruction-following LLM. Check that both run on your hardware.
- [ ] Store credentials and connection settings in environment variables or a local `.env` file; exclude secrets from Git.

**Done when:** Python and Docker work, your selected models respond, and you have a test document.

## Phase 2 — Set up PostgreSQL and pgvector

- [ ] Run a PostgreSQL Docker image that includes pgvector. Use a persistent Docker volume so database data survives container replacement.
- [ ] Create a database and connect using a SQL client.
- [ ] Enable the extension with `CREATE EXTENSION IF NOT EXISTS vector;`.
- [ ] Create a table for document chunks. Include an ID, source path, chunk number, original chunk text, embedding, file hash or modified time, and optional page number.
- [ ] Set the vector column dimension to the selected embedding model's actual output size.
- [ ] Configure a database user and password and restrict access appropriately. Do not commit credentials.

**Done when:** You can connect, verify the vector extension, and insert and retrieve a sample record.

> Existing progress: PostgreSQL with pgvector and a text ingestion run were previously completed. These steps can be checked rather than repeated if that setup is still available. Do not delete the existing database just to follow this plan.

## Phase 3 — Build document ingestion

- [ ] Read the sample text file and check the extracted text for missing or corrupted characters.
- [ ] Split the text into meaningful chunks, preferably at paragraph or sentence boundaries. Start with a moderate chunk size and a small overlap; tune using real questions rather than assuming one size works for everything.
- [ ] Use the embedding model to create a vector for each chunk. Follow any model-specific instructions for encoding documents.
- [ ] Save each chunk's text, embedding and source metadata in PostgreSQL.
- [ ] Record the embedding model and its version with the index. Use a compatible query encoding from the same model for searches.
- [ ] Make ingestion repeatable: unchanged files should not be duplicated; changed files should have old chunks replaced after successful processing; deleted files should have their chunks removed when a rescan confirms deletion.
- [ ] Report files processed, skipped and failed, without silently discarding errors.

**Done when:** Database records contain readable chunks and matching vectors, and running ingestion twice does not create duplicates.

## Phase 4 — Test retrieval before adding an LLM

- [ ] Write a search script that accepts a question and creates its embedding with the same model used for the documents, including any model-specific query instructions.
- [ ] Compare the question vector to stored vectors using an appropriate similarity metric, such as cosine distance, and return the most relevant chunks.
- [ ] Display each result's text, source filename, location and similarity score or distance.
- [ ] Try at least 10 questions, including paraphrases, exact terms and a question whose answer is absent. Check whether the expected passages appear near the top.
- [ ] Adjust text extraction, chunking and the number of results as needed. If exact names or codes are missed, consider combining keyword and vector search later.

**Done when:** Relevant passages can be found reliably for your sample questions. Similarity is a ranking signal, not proof that a passage answers the question.

## Phase 5 — Add the LLM

- [ ] Create a prompt containing the user's question and the retrieved passages, with clear source labels.
- [ ] Ask the LLM to answer from the supplied passages, cite the relevant source labels, and say when there is insufficient information.
- [ ] Display the answer and source references. Where practical, include page or chunk location so you can verify it.
- [ ] Test an answerable question, an ambiguous question, conflicting documents and a question not covered by the files. Check both the answer and its cited passages.
- [ ] Limit the amount of retrieved text sent to the model so it fits the model's context window.

**Done when:** You can ask questions in the terminal and receive useful answers with verifiable sources, including an honest response when evidence is missing.

## Phase 6 — Expand and maintain

- [ ] Add folders and file types one at a time. For PDFs and Word files, verify extraction; scanned PDFs need OCR.
- [ ] Add a manual rescan first; later consider scheduled or automatic change detection.
- [ ] Build a simple interface if the command line becomes inconvenient.
- [ ] Add a retrieval index only when the collection is large enough to need it; measure speed and retrieval quality before and after.
- [ ] Add an agent and a document-search tool only if tasks require multiple searches or other tools. Basic question answering does not require one.
- [ ] Back up original files and the database, and test restoration. Review access permissions and protect logs and credentials.
- [ ] Maintain a small set of questions with expected sources to check retrieval and answer quality after changes.

## First milestone

A single `.txt` file is indexed into PostgreSQL. A Python script accepts a question, displays relevant passages, and uses an LLM to answer with the source filename. Once this works, add more files and features.
