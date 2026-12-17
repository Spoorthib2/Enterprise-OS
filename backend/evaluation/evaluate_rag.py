import json
import time
from pathlib import Path

from sentence_transformers import SentenceTransformer

from app.services.rag_service import answer_question
from evaluation.evaluation_metrics import evaluate_answer


BASE_DIR = Path(__file__).resolve().parent

TEST_FILE = BASE_DIR / "test_questions.json"
RESULT_FILE = BASE_DIR / "evaluation_results.json"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def load_test_questions() -> list[dict]:
    with open(TEST_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def run_evaluation() -> None:

    test_questions = load_test_questions()

    print("\n==============================")
    print(" EnterpriseOS RAG Evaluation")
    print("==============================\n")

    print("Loading evaluation model...")

    evaluation_model = SentenceTransformer(
        EMBEDDING_MODEL
    )

    print("Evaluation model loaded.\n")

    results = []

    total_time = 0.0
    successful_tests = 0

    for index, test in enumerate(test_questions, start=1):

        question = test["question"]
        expected_answer = test["expected_answer"]

        print(f"Test {index}/{len(test_questions)}")
        print(f"Question: {question}")

        start_time = time.perf_counter()

        try:

            actual_answer = answer_question(question)

            elapsed_time = time.perf_counter() - start_time

            metrics = evaluate_answer(
                evaluation_model,
                expected_answer,
                actual_answer,
            )

            result = {
                "question": question,
                "expected_answer": expected_answer,
                "actual_answer": actual_answer,
                "semantic_similarity": metrics[
                    "semantic_similarity"
                ],
                "latency_seconds": round(elapsed_time, 3),
                "status": "SUCCESS",
            }

            results.append(result)

            total_time += elapsed_time
            successful_tests += 1

            print(
                f"Semantic similarity: "
                f"{metrics['semantic_similarity']:.4f}"
            )

            print(
                f"Latency: "
                f"{elapsed_time:.3f} seconds"
            )

            print("Status: SUCCESS\n")

        except Exception as error:

            elapsed_time = time.perf_counter() - start_time

            result = {
                "question": question,
                "expected_answer": expected_answer,
                "actual_answer": None,
                "semantic_similarity": 0.0,
                "latency_seconds": round(elapsed_time, 3),
                "status": "FAILED",
                "error": str(error),
            }

            results.append(result)

            print(f"ERROR: {error}\n")

    # ----------------------------------------
    # Overall metrics
    # ----------------------------------------

    total_tests = len(test_questions)

    success_rate = (
        successful_tests / total_tests
        if total_tests
        else 0.0
    )

    successful_scores = [
        result["semantic_similarity"]
        for result in results
        if result["status"] == "SUCCESS"
    ]

    average_similarity = (
        sum(successful_scores) / len(successful_scores)
        if successful_scores
        else 0.0
    )

    average_latency = (
        total_time / successful_tests
        if successful_tests
        else 0.0
    )

    evaluation_summary = {
        "total_tests": total_tests,
        "successful_tests": successful_tests,
        "success_rate": round(success_rate, 4),
        "average_semantic_similarity": round(
            average_similarity,
            4,
        ),
        "average_latency_seconds": round(
            average_latency,
            3,
        ),
    }

    final_output = {
        "summary": evaluation_summary,
        "tests": results,
    }

    with open(
        RESULT_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            final_output,
            file,
            indent=4,
            ensure_ascii=False,
        )

    # ----------------------------------------
    # Print summary
    # ----------------------------------------

    print("==============================")
    print(" Evaluation completed")
    print("==============================")

    print(
        f"Success rate: "
        f"{success_rate * 100:.1f}%"
    )

    print(
        f"Average semantic similarity: "
        f"{average_similarity:.4f}"
    )

    print(
        f"Average latency: "
        f"{average_latency:.3f} seconds"
    )

    print(
        f"\nResults saved to:\n"
        f"{RESULT_FILE}"
    )

    print("==============================\n")


if __name__ == "__main__":
    run_evaluation()