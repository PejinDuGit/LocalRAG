# Local RAG Progress Log

This log records completed work, important discussions and the next step.
The broader original plan is in [plan.md](plan.md).

## Current status

- The user reports that the Python prototype completed the first milestone:
  indexing a TXT file, searching it and answering a terminal question with its
  source. This was not independently retested on 2026-12-06.
- The existing Python files include TXT ingestion and vector search. The
  checked-in `search.py` displays retrieved passages and similarity scores; it
  does not currently generate an LLM answer.
- The database reached by `search.py` on port 15433 has pgvector 0.8.7 but no
  user tables or views. The running PostgreSQL container has a volume mounted
  for its data and is bound to localhost. The prototype's `ingest.py` still
  points to port 5433.
- Ollama lists `embeddinggemma:latest`, an embedding-only model with 768
  dimensions and a 2048-token context. No chat model is currently listed.
- The C# scaffold targets .NET 10; a compatible SDK and runtime are installed.
- The C# solution now supports UTF-8 TXT ingestion. Retrieval and LLM answers
  have not yet been implemented in C#.
- Reference PDF and Word documents are present locally; their presence does
  not establish that they have been ingested.

## Decisions and direction

- Keep the Python prototype as a reference and develop the new solution in C#.
- First reproduce TXT retrieval and source-cited answering in C#, then expand
  to multiple documents and PDF ingestion. Word ingestion and follow-up
  conversation context are later improvements.
- Keep processing and services local. Preserve existing database data and
  inspect the schema and model configuration before integration.
- Use the database reachable on port 15433 as the C# migration target.

## Log

### 2026-12-06

- Reviewed the available project context to recap the previous milestone and
  identify the C# scaffold as the current starting point. Prior conversation
  history was not available.
- Created this log and added instructions for the local RAG agent to maintain
  it after completed work and significant discussions.
- Discussed migrating the prototype to C# with eventual TXT, PDF and Word
  support. Recommended implementing and verifying the TXT flow first, then
  adding PDF and Word separately. The user chose TXT first.
- Inspected the C# scaffold, Ollama model list, and database configuration
  without changing application code or database data. The original ingest
  connection timed out; after the user updated `search.py` to port 15433,
  read-only inspection found pgvector but no user tables or views in the
  configured database. The location of any previously indexed data is
  unknown. No ingestion or retrieval tests were run.
- The user selected the database on port 15433 as the migration target.
- The user approved implementing C# TXT ingestion. Added environment-based
  database configuration, paragraph/sentence-aware chunking, Ollama
  embeddings, source and model metadata, unchanged-file skipping and
  transactional replacement of changed files. Deleted files are not removed
  automatically.
- Verified four C# tests, including repeat ingestion and preservation of old
  chunks after embedding and database failures, using a temporary PostgreSQL
  schema and a simulated Ollama service. A separate smoke test with real
  Ollama and pgvector verified UTF-8 text, 768-dimensional vectors, skipping
  an unchanged file and replacing changed chunks. Temporary test schemas and
  files were removed. The target database's permanent tables will be created on
  the first successful user ingestion.
- Changed the C# CLI entry point from top-level statements to an explicit
  `Program.Main` at the user's request; ingestion behavior remains unchanged.
  Three unit tests and CLI argument checks passed; the database integration
  test was skipped because its test connection was not configured.
- Added local `app.settings.json` loading to the C# CLI, with environment
  variables taking precedence. The local settings file is git-ignored, and an
  example file documents the configurable database connection, embedding
  model, and Ollama URL. Verified JSON loading and environment override with
  tests; the solution test run passed four tests, with the database integration
  test skipped because its test connection was not configured. Confirmed the
  settings file copies to build output and is ignored by Git.
- Rewrote `IngestionService.cs` using traditional block namespace and
  constructor syntax, explicit braces for control-flow blocks, and classic
  `using` blocks instead of primary constructors, raw string literals, and
  using declarations. The project builds without warnings and four non-database
  tests pass. The PostgreSQL integration test could not run because Docker
  Desktop is not available and the configured database port refused the
  connection.
- Updated the Local RAG agent instructions to require traditional, explicit
  C# syntax for future code, including block namespaces, explicit constructors,
  braces for every control-flow body, and conventional using blocks.

## Next step

Agree on and approve the C# retrieval step. A chat model will be needed later
for source-cited answers.
