from functools import lru_cache
from langchain_community.document_compressors import FlashrankRerank
from backend.rag_components import (
    create_embeddings,
    create_vector_store,
    retrieve_documents,
)

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# 1. Initialize LLM
llm = ChatOllama(
    model="qwen3.5:4b",
    temperature=0,
    reasoning=False,
)
@lru_cache(maxsize=1)
def get_reranker():
    return FlashrankRerank(
        model="ms-marco-MiniLM-L-12-v2",
        top_n=4,
    )

# 2. Create prompt template
prompt = ChatPromptTemplate.from_template("""
Answer the question using only the provided context.

If the context does not contain the answer,
say you could not find the answer in the provided documents.

At the end of your answer, mention the source document names
using the source information provided in the context.

Important citation rules:
- Cite only source filenames that appear in the context.
- Do not invent source names.
- If multiple sources support the answer, mention all relevant sources.
- If no source supports the answer, say so.

Chat history:
{chat_history}

Context:
{context}

Question:
{question}
""")

# 3. Build LCEL chain
generation_chain = prompt | llm | StrOutputParser()

contextualize_prompt = ChatPromptTemplate.from_template("""
Given the conversation history and the latest question,
rewrite the latest question as a standalone question.

Replace references such as "it", "that facility",
"they", and "the company" with their actual names
from the conversation history.

Do not answer the question.
Only return the rewritten question.

Chat history:
{chat_history}

Latest question:
{question}
""")

contextualize_chain = (
    contextualize_prompt
    | llm
    | StrOutputParser()
)

def ask_question(
    question: str,
    chat_history: str = "",
    return_details: bool = False,
):

    print("Step 1: Creating embeddings...")
    embeddings = create_embeddings()

    print("Step 2: Connecting to ChromaDB...")
    vector_store = create_vector_store(embeddings)

    print("Step 3: Understanding the question...")

    if chat_history.strip():
        standalone_question = contextualize_chain.invoke({
            "question": question,
            "chat_history": chat_history,
        })
    else:
        standalone_question = question

    print("Standalone question:", standalone_question)

    print("Step 4: Retrieving candidate documents...")

    documents = retrieve_documents(
        vector_store,
        standalone_question,
        k=12,
    )

    print(f"Retrieved {len(documents)} candidate chunks.")

    print("Step 5: Reranking candidate documents...")

    reranker = get_reranker()

    documents = reranker.compress_documents(
        documents,
        standalone_question,
    )

    print(f"Selected {len(documents)} relevant chunks.")

    if not documents:
        answer = "I couldn't find relevant information in your documents."

        if return_details:
            return {
                "answer": answer,
                "context": "",
                "sources": [],
            }

        return answer

    # Combine retrieved document chunks
    context = "\n\n".join(
        f"Source: {document.metadata.get('source', 'Unknown')}\n"
        f"Content: {document.page_content}"
        for document in documents
    )

    print("Step 6: Generating answer with Qwen...")

    answer = generation_chain.invoke({
        "question": question,
        "context": context,
        "chat_history": chat_history,
    })

    print("Step 7: Answer generation completed!")

    if return_details:
        return {
            "answer": answer,
            "context": context,
            "sources": list({
                document.metadata.get("source", "Unknown")
                for document in documents
            }),
        }

    return answer