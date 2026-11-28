
import json

from pathlib import Path

from backend.rag_pipeline import ask_question
from evals.evaluation import evaluate_answer


# 1. Locate the evaluation dataset
BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "evaluation_dataset.json"

# 2. Load the evaluation questions
with open(DATASET_PATH, "r", encoding="utf-8") as file:
    evaluation_dataset = json.load(file)

print(f"Loaded {len(evaluation_dataset)} evaluation questions.")




# 3. Run evaluation questions through the RAG pipeline
for item in evaluation_dataset:

    print("\n" + "=" * 60)
    print(f"Question: {item['question']}")

    rag_result = ask_question(
        question=item["question"],
        return_details=True,
    )

    generated_answer = rag_result["answer"]
    retrieved_context = rag_result["context"]

    print("\nGenerated Answer:")
    print(generated_answer)

    print("\nRetrieved Sources:")
    print(rag_result["sources"])



    # Evaluate the generated answer
    evaluation_result = evaluate_answer(
        question=item["question"],
        reference_answer=item["reference_answer"],
        retrieved_context=retrieved_context,
        generated_answer=generated_answer,
    )

    print("\nEvaluation Scores:")
    print(json.dumps(evaluation_result, indent=4))
