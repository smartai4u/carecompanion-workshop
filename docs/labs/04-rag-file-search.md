# Lab 4: Grounded answers with File Search (RAG)

**Time:** 20 minutes

## Objective
Index the hospital policies and answer questions from them with citations.

## Concepts
- **Retrieval-augmented generation:** find relevant passages first, then answer from them.
- **File Search:** a managed tool. Foundry chunks, embeds and searches your files for you.
- **Citations:** the response carries annotations naming the source files.

## Steps
1. Read the documents in [data/policies](../../data/policies) and `ensure_vector_store` in [knowledge.py](../../src/carecompanion/knowledge.py).
2. Run:
   ```powershell
   python labs/lab04_rag.py
   ```
3. Ask:
   - `What are the ICU visiting hours?`
   - `Which scans need pre-authorisation?`
   - `What is the parking fee?`

## Expected behaviour
- ICU: 11:00-13:00 and 17:00-19:00, with `[sources] visiting-hours.md`.
- Scans: MRI and CT, citing the billing policy.
- Parking: not covered by the documents, and it says so.

## Checkpoint
Each factual answer lists a source file.

## Try it
Change a visiting time in `visiting-hours.md`. The existing store does not update itself; delete it in the portal, or call `ensure_vector_store(recreate=True)`, then run the lab again.

> Embeddings in File Search are managed by the service. To choose your own embedding model and chunking, continue to Lab 5.

Next: [Lab 5](05-ai-search.md)
