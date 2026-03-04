
# =========================
# Section 11.1: The Core Mechanics of Semantic Search and Embeddings
# =========================
import openai

client = openai.OpenAI(api_key="your_api_key_here")

def get_embedding(text):
    """Translates text into a mathematical vector."""
    response = client.embeddings.create(
        input=text,
        model="text-embedding-3-small"
    )
    # Returns a list of 1,536 floating-point numbers
    return response.data[0].embedding

sample_text = "Patient presents with acute chest pain."
vector = get_embedding(sample_text)

print(f"Generated {len(vector)} dimensions for the text.")
print(f"First three coordinates: {vector[:3]}")

# =========================
# Section 11.2: Building a Vector Database for Enterprise Knowledge
# =========================
import chromadb

# Initialize a local vector database instance
chroma_client = chromadb.PersistentClient(path="./enterprise_vector_db")

# Create a collection to hold our specific documents
collection = chroma_client.get_or_create_collection(name="patient_records")

# Sample enterprise data
documents = [
    "Patient 101 has a history of severe penicillin allergy.",
    "Patient 102 was prescribed 50mg of Sertraline for anxiety.",
    "Patient 103 shows symptoms of elevated blood pressure."
]
metadata = [{"patient_id": "101"}, {"patient_id": "102"}, {"patient_id": "103"}]
ids = ["doc1", "doc2", "doc3"]

# Add data to the vector database (Chroma automatically handles embedding here)
collection.add(
    documents=documents,
    metadatas=metadata,
    ids=ids
)
print("Enterprise data successfully stored in Vector DB.")
# Querying the database based on meaning
results = collection.query(
    query_texts=["Are there any known reactions to antibiotics?"],
    n_results=1 # Return the top 1 most relevant document
)

print(f"Retrieved Document: {results['documents'][0][0]}")

# =========================
# Section 11.3: Connecting Proprietary Documents to Generative Models
# =========================
def generate_rag_response(user_question):
    # Step 1: Retrieve context from the Vector DB
    retrieval_results = collection.query(
        query_texts=[user_question],
        n_results=1
    )
    retrieved_fact = retrieval_results['documents'][0][0]
    
    # Step 2: Construct the restrictive prompt
    system_prompt = f"""
    You are a clinical AI assistant. Answer the user's question using 
    ONLY the following retrieved context. If the context does not 
    contain the answer, state that you do not know.
    
    Retrieved Context: {retrieved_fact}
    """
    
    # Step 3: Generate the response via LLM
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_question}
        ]
    )
    
    return response.choices[0].message.content

# Executing the full RAG pipeline
answer = generate_rag_response("Can I prescribe penicillin to Patient 101?")
print(answer)
