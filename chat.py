import time
from langdetect import detect, LangDetectException
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from groq import Groq

# ============================================
# 🔑 CONFIGURATION - PUT YOUR API KEYS HERE
# ============================================
QDRANT_HOST = "PUT_YOUR_QDRANT_CLUSTER_URL_HERE"
QDRANT_API_KEY = "PUT_YOUR_QDRANT_API_KEY_HERE"
COLLECTION_NAME = "marine_kb_local"
GROQ_API_KEY = "PUT_YOUR_GROQ_API_KEY_HERE"

# ============================================
# Initialize Qdrant Client
# ============================================
client = QdrantClient(url=QDRANT_HOST, api_key=QDRANT_API_KEY)

# ============================================
# Embedding Model
# ============================================
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def get_embedding(text):
    """Convert text to embedding (AI fingerprint)"""
    return model.encode(text).tolist()

# ============================================
# LLM Setup (Groq)
# ============================================
groq_client = Groq(api_key=GROQ_API_KEY)
GROQ_MODEL = "openai/gpt-oss-20b"

def query_groq(prompt):
    """Send prompt to Groq LLM and get response"""
    completion = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_completion_tokens=500,
        top_p=0.9
    )
    return completion.choices[0].message.content.strip()

# ============================================
# Document Retriever
# ============================================
def retrieve_docs(user_query, k=3):
    """Search vector database for relevant documents"""
    query_vec = get_embedding(user_query)
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vec,
        limit=k
    ).points
    return [r.payload["content"] for r in results]

# ============================================
# Main Response Generator
# ============================================
def get_response(user_message, history):
    """
    Main function to generate chatbot response
    - Detects language (French/English)
    - Retrieves relevant documents
    - Generates response using LLM
    """
    
    # Detect language
    try:
        language = detect(user_message)
    except LangDetectException:
        language = "en"

    # Retrieve relevant documents from database
    context_docs = retrieve_docs(user_message)
    context_text = "\n".join(context_docs)

    # Set persona based on language
    if language == "fr":
        persona = (
            "Tu es 'Marino', une IA experte en écosystèmes marins. "
            "Ton ton est pédagogique et amical. "
            "Réponds uniquement avec les informations du contexte. "
            "Si tu ne sais pas, dis 'Je ne sais pas d'après mes sources.' "
            "Si la question est hors sujet, dis 'Je suis uniquement un expert en écosystèmes marins.' "
            "Réponse concise (<60 mots)."
        )
    else:
        persona = (
            "You are 'Marino', a marine ecosystems AI expert. "
            "Friendly and educational tone. "
            "Answer only using context. "
            "If you don't know, say 'I don't know based on my sources.' "
            "If off-topic, say 'I'm only an expert in marine ecosystems.' "
            "Keep responses concise (<60 words)."
        )

    # Build the prompt
    prompt = f"""
{persona}

INSTRUCTIONS:
- Only use context provided.
- Keep language simple and clear.
- Admit missing info.
- Reject off-topic questions politely.
- Keep responses <60 words.

CONTEXT:
{context_text}

USER QUESTION:
{user_message}

RESPONSE:
"""
    
    # Simulate typing indicator
    print("Marino is typing...", end="\r")
    time.sleep(1)
    
    # Get response from LLM
    bot_reply = query_groq(prompt)
    
    # Add to history
    history.append((user_message, bot_reply))
    
    return bot_reply

# ============================================
# Terminal Chat Interface
# ============================================
def main():
    """Main loop for terminal chatbot"""
    print("🌊 Marino: Marine Conservation Chatbot (type 'exit' to quit)\n")
    history = []

    while True:
        user_input = input("You: ")
        
        # Exit condition
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye! 🌊")
            break
        
        # Skip empty input
        if not user_input.strip():
            continue
        
        try:
            reply = get_response(user_input, history)
            print(f"Marino: {reply}\n")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            print("Make sure your API keys are correct!\n")

if __name__ == "__main__":
    main()
