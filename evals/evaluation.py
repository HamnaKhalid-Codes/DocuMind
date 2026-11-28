
import json

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# 1. Initialize the local LLM judge
judge_llm = ChatOllama(
    model="qwen3.5:4b",
    temperature=0,
    reasoning=False,
)


# 2. Define the evaluation prompt
judge_prompt = ChatPromptTemplate.from_template("""
You are an impartial evaluator for a Retrieval-Augmented Generation system.

Evaluate the generated answer using the question, reference answer,
and retrieved context.

Give each metric a score from 1 to 5.

Evaluation metrics:

1. Faithfulness:
Does the generated answer contain only information supported
by the retrieved context?

2. Answer Relevance:
Does the generated answer directly address the question?

3. Answer Correctness:
How accurately does the generated answer match the reference answer?

Scoring guide:
5 = Excellent
4 = Good
3 = Partially correct
2 = Mostly incorrect
1 = Completely incorrect

Question:
{question}

Reference Answer:
{reference_answer}

Retrieved Context:
{retrieved_context}

Generated Answer:
{generated_answer}

Return ONLY valid JSON in this exact format:

{{
    "faithfulness": {{
        "score": 1,
        "reason": "Explanation"
    }},
    "answer_relevance": {{
        "score": 1,
        "reason": "Explanation"
    }},
    "answer_correctness": {{
        "score": 1,
        "reason": "Explanation"
    }}
}}
""")


# 3. Build the evaluation chain using LCEL
evaluation_chain = (
    judge_prompt
    | judge_llm
    | StrOutputParser()
)


# 4. Evaluate one generated answer
def evaluate_answer(
    question: str,
    reference_answer: str,
    retrieved_context: str,
    generated_answer: str,
) -> dict:

    result = evaluation_chain.invoke({
        "question": question,
        "reference_answer": reference_answer,
        "retrieved_context": retrieved_context,
        "generated_answer": generated_answer,
    })

    # Convert the LLM's JSON response into a Python dictionary
    result = result.strip()

    if result.startswith("```"):
        result = result.split("\n", 1)[1]
        result = result.rsplit("```", 1)[0]

    return json.loads(result)
