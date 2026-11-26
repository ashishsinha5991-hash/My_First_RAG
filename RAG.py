import requests
import numpy as np
import pathlib as path
import re

OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3:4b-instruct"


def embed_text(texts, batch_size=32):

    all_embeddings = []

    for i in range(0, len(texts), batch_size):

        batch = texts[i:i + batch_size]

        r = requests.post(
            f"{OLLAMA}/api/embed",
            json={
                "model": EMBED_MODEL,
                "input": batch
            },
            timeout=120
        )

        if r.status_code != 200:
            print("Embedding Error:", r.text)
            r.raise_for_status()

        response = r.json()

        all_embeddings.extend(response["embeddings"])

        print(f"Embedded {min(i + batch_size, len(texts))}/{len(texts)} chunks")

    return np.array(all_embeddings)

def ask_llm(prompt):
    r= requests.post(f"{OLLAMA}/api/chat", json={"model": CHAT_MODEL, "stream": False, 
    "messages": [{"role": "user", "content": prompt}]})
    return r.json()["message"]["content"]

print(ask_llm("What is the capital of India?"))

chunks = []
table_labels = [
    "Café name",
    "Address",
    "Phone",
    "Email",
    "Regular hours",
    "Last food order",
    "Last beverage order",
    "Seating",
    "Service modes"
]

for file in path.Path("docs").glob("*.md"):

    content = file.read_text(encoding="utf-8")

    paragraphs = re.split(r"\n\s*\n", content)

    current_heading = "General Information"

    i = 0

    while i < len(paragraphs):

        paragraph = paragraphs[i].strip()

        if not paragraph:
            i += 1
            continue

        # Detect section headings
        if re.match(r"^(#{1,6}\s+|\d+\.\s+)", paragraph):

            current_heading = re.sub(
                r"^(#{1,6}\s+|\d+\.\s+)",
                "",
                paragraph
            ).strip()

            i += 1
            continue

        # Merge table labels with their values
        if paragraph in table_labels and i + 1 < len(paragraphs):

            value = paragraphs[i + 1].strip()

            chunk = (
                f"Section: {current_heading}\n"
                f"{paragraph}: {value}"
            )
            # Add additional context for address retrieval
            if paragraph == "Address":
                chunk = (
                    f"Section: {current_heading}\n"
                    f"Café location and full street address: {value}\n"
                    f"The café is located in Indiranagar, Bengaluru, India."
                )
            

            chunks.append(chunk)

            i += 2
            continue

        # Normal paragraph
        chunk = f"Section: {current_heading}\n{paragraph}"

        chunks.append(chunk)

        i += 1


print(f"Total chunks created: {len(chunks)}")

chunk_vectors = embed_text(chunks)

print(f"Indexed {len(chunks)} chunks")

def retrieve(query, k=8):
    query_vector = embed_text([query])
    # Calculate dot product and convert to 1D
    dot_products = (chunk_vectors @ query_vector.T).flatten()
    # Calculate cosine similarity
    scores = dot_products / (
        np.linalg.norm(chunk_vectors, axis=1)
        * np.linalg.norm(query_vector)
    )
    # Get indices of top matching chunks
    top_indices = np.argsort(scores)[::-1][:k]

    results = []

    for i in top_indices:
        results.append({
            "chunk": chunks[i],
            "score": float(scores[i])
        })

    return results



while True:
    query = input("\nEnter a query: ")

    if query.lower() == "exit":
        break

    results = retrieve(query)

    print("\n--- RETRIEVED CHUNKS ---")

    for i, result in enumerate(results):

        print(f"\nChunk {i+1}")
        print(f"Similarity Score: {result['score']:.4f}")
        print(result["chunk"])

    context = "\n\n".join(
        result["chunk"] for result in results
    )

    prompt = f"""
    You are a helpful customer support assistant for Brew Haven Café.

    Answer the customer's question using ONLY the provided context.

    CONTEXT:
    {context}

    CUSTOMER QUESTION:
    {query}

    INSTRUCTIONS:

    1. Answer directly and naturally.
    2. Combine relevant information from multiple chunks when necessary.
    3. Do not repeat the same information.
    4. Do not invent policies, contact details, prices or availability.
    5. Distinguish between confirmed policies and recommendations.
    6. If the handbook does not contain the requested information,
    clearly say that it does not specify.
    7. For large-group requests, explain the seating capacity
    and reservation policy without guaranteeing availability.

    Keep the response concise and customer-friendly.

    ANSWER:
    """

    print("\n--- FINAL ANSWER ---")
    print(ask_llm(prompt))


