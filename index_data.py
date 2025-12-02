
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, PointStruct
from langchain_community.document_loaders import JSONLoader
from sentence_transformers import SentenceTransformer

"""
======================================================
Build a Vector Database with Qdrant 
======================================================

This script will:
1. Load your JSON Knowledge Base (KB)
2. Generate embeddings 
3. Create a Qdrant collection (cloud)
4. Insert all documents with embeddings
5. Run a similarity search
"""


# ======================================================
# 1. CONFIGURATION (for workshop simplicity we keep keys inline)
# ======================================================

QDRANT_HOST = "https://1bdbba78-17ed-48c4-951d-4b76a24d3c42.eu-west-2-0.aws.cloud.qdrant.io:6333"
QDRANT_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.AS3AsHWwQ-8JHNl4VRkuW1pya47XdXc20WIq6UVe17U"

COLLECTION_NAME = "marine_kb_local"
EMBEDDING_SIZE = 384  

# ======================================================
# 2. LOAD JSON KNOWLEDGE BASE
# ======================================================

loader = JSONLoader(
    file_path="./dataset/cleaned_wdata_final.json",
    jq_schema=".[].chapters[].content",
    text_content=True
)

documents = loader.load()
print(f"📄 Loaded {len(documents)} documents.\n")

# ======================================================
# 3. LOAD LOCAL EMBEDDING MODEL
# ======================================================

print("🔧 Loading local embedding model...")
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
print("✅ Model loaded.\n")

def get_local_embedding(text: str):
    """Generate vector using local MiniLM model."""
    return model.encode(text).tolist()

# ======================================================
# 4. CONNECT TO QDRANT CLOUD
# ======================================================

client = QdrantClient(
    url=QDRANT_HOST,
    api_key=QDRANT_API_KEY
)

existing = [c.name for c in client.get_collections().collections]

if COLLECTION_NAME not in existing:
    print("🛠 Creating new Qdrant collection...")

    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=EMBEDDING_SIZE,
            distance="Cosine"
        )
    )

    print(f"✅ Collection '{COLLECTION_NAME}' created.\n")
else:
    print(f"ℹ️ Collection '{COLLECTION_NAME}' already exists.\n")

# ======================================================
# 5. INSERT DOCUMENTS
# ======================================================

BATCH_SIZE = 20  # number of points per batch
points_batch = []

print("🔄 Computing embeddings and preparing points...")

for idx, doc in enumerate(documents):
    text = doc.page_content
    emb = get_local_embedding(text)

    points_batch.append(
        PointStruct(
            id=idx,
            vector=emb,
            payload={"content": text}
        )
    )

    # When batch is full, send it
    if len(points_batch) >= BATCH_SIZE:
        client.upsert(collection_name=COLLECTION_NAME, points=points_batch)
        points_batch = []

# Insert any remaining points
if points_batch:
    client.upsert(collection_name=COLLECTION_NAME, points=points_batch)

print(f"🚀 Inserted {len(documents)} documents into '{COLLECTION_NAME}'.\n")

# ======================================================
# 6. TEST SEARCH (NEW QDRANT CLIENT API)
# ======================================================

query = "Tell me about coral reefs and marine biodiversity"
print(f"🔍 Searching for: '{query}'\n")

q_vec = get_local_embedding(query)

# New API for search
results = client.query_points(
    collection_name=COLLECTION_NAME,
    query=q_vec,
    limit=3
).points

print("🎯 Top 3 results:\n")
for i, r in enumerate(results):
    print(f"{i+1}. {r.payload['content']}\n")
