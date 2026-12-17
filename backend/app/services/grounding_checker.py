from app.services.ollama_client import generate_answer


def check_grounding(
    question: str,
    context: str,
    answer: str,
) -> dict[str, str]:

    prompt = f"""
You are a strict factual grounding checker.

Determine whether the answer is supported by the document context.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
{answer}

Rules:

- If the answer is supported by the context, return:
GROUNDED

- If the answer contains information that is not supported
by the context, return:
NOT_GROUNDED

- Do not use outside knowledge.

Return ONLY:
GROUNDED
or
NOT_GROUNDED
"""

    result = generate_answer(prompt).strip().upper()

    # DEBUG: show exactly what the grounding model returned
    print("\n================ GROUNDING CHECK ================")
    print("Question:", question)
    print("Answer:", answer)
    print("Grounding model output:", result)
    print("==================================================\n")

    if "NOT_GROUNDED" in result:
        status = "NOT_GROUNDED"
    else:
        status = "GROUNDED"

    return {
        "status": status,
        "reason": result,
    }