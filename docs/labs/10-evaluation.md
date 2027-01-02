# Lab 10: Evaluate answer quality

**Time:** 25 minutes

## Objective
Replace "it looks right" with scores you can compare between versions.

## Concepts
- **Groundedness:** is the answer supported by the context?
- **Relevance:** does it address the question?
- **Completeness:** does it cover the expected answer?
- The evaluators use a model as the judge, so scores vary a little between runs and cost tokens.

## Steps
1. Read [questions.jsonl](../../data/eval/questions.jsonl).
2. Run:
   ```powershell
   python labs/lab10_evaluate.py
   ```
3. Open `output/eval_results.json` and find the lowest-scoring row and the judge's reason.

## Expected output
A metrics summary with scores on a 1 to 5 scale and pass rates.

## Checkpoint
You can name the weakest question and say why it scored low.

## Try it
Change `POLICY` in `prompts.py` (for example, remove the citation rule), evaluate again and compare.

## Clean up
You have finished the core labs. Optional next step: [Lab 11, A2A](11-a2a.md). When you are done, delete your resources: [cost and cleanup](../cost-and-cleanup.md).
