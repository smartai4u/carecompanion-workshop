"""Lab 10: measure answer quality with the Azure AI Evaluation SDK."""

import json
import os

from azure.ai.evaluation import GroundednessEvaluator, RelevanceEvaluator, ResponseCompletenessEvaluator, evaluate
from azure.ai.projects.models import FileSearchTool

from carecompanion.config import DATA_DIR, OUTPUT_DIR, credential, settings
from carecompanion.foundry import Chat, create_agent
from carecompanion.knowledge import ensure_vector_store, policy_files
from carecompanion.prompts import POLICY


def main() -> None:
    agent = create_agent("carecompanion-policy", POLICY, [FileSearchTool(vector_store_ids=[ensure_vector_store()])])
    context = "\n\n".join(p.read_text(encoding="utf-8") for p in policy_files())

    rows = []
    for line in (DATA_DIR / "eval" / "questions.jsonl").read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        item["response"] = Chat(agent.name).send(item["query"])
        item["context"] = context
        rows.append(item)
    OUTPUT_DIR.mkdir(exist_ok=True)
    dataset = OUTPUT_DIR / "eval_responses.jsonl"
    dataset.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    judge = {
        "azure_endpoint": settings().resource_endpoint,
        "azure_deployment": settings().chat_model,
        "api_version": os.getenv("EVAL_API_VERSION", "2025-04-01-preview"),
    }
    options = {"model_config": judge, "credential": credential(), "is_reasoning_model": True}
    result = evaluate(
        data=str(dataset),
        evaluators={
            "groundedness": GroundednessEvaluator(**options),
            "relevance": RelevanceEvaluator(**options),
            "completeness": ResponseCompletenessEvaluator(**options),
        },
        output_path=str(OUTPUT_DIR / "eval_results.json"),
    )
    print(json.dumps(result["metrics"], indent=2))


if __name__ == "__main__":
    main()
