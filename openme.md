🌊 Marino Chatbot : RAG Workshop 

Welcome! This tutorial will teach you how to build and run your own marine ecosystem chatbot using AI and vector databases.

📚 What You'll Learn

-Build a vector database (Qdrant)
-Create embeddings with AI
-Query an LLM (Groq) for responses
-Deploy a web interface with Streamlit

🎯 Step 1: Get Your API Keys
You'll need two API keys. Think of them as your "password" to use external services.

1A. Get Qdrant API Key (Vector Database)

Go to https://cloud.qdrant.io
Click "Sign Up" and create an account
Create a new Cluster
Once created, click on your cluster
Copy these two things:

Cluster URL (looks like: https://xxxxx.qdrant.io)
API Key (a long string of characters)

💾 Save them somewhere safe - you'll need them in 5 minutes!

1B. Get Groq API Key (Language Model)

Go to https://console.groq.com
Click "Sign Up" and create an account
Navigate to "API Keys"
Click "Create New API Key"
Copy your API Key

💾 Save this too!

📦 Step 2: Install Python Packages
Open your terminal/command prompt and run:

pip install -r requirements.txt

-What gets installed:

langdetect - Detects language (French/English)
qdrant-client - Connects to vector database
sentence-transformers - Creates embeddings (AI fingerprints)
groq - Connects to LLM (AI model)
langchain-community - Loads JSON data
streamlit - Creates web interface

🔑 Step 3: Add Your API Keys to the Code
Open chat.py
Find these lines at the top:
QDRANT_HOST = "https://3a21d671-4dd8-49cc-a714-b482a2933081.europe-west3-0.gcp.cloud.qdrant.io"
QDRANT_API_KEY = "...................."
GROQ_API_KEY = "...................."

Replace them with YOUR keys

📊 Step 4: Index Your Data
The file index_data.py takes your knowledge base and builds a searchable database.
bashpython index_data.py
What happens:

Reads dataset/cleaned_wdata_final.json
Converts text into embeddings (AI fingerprints)
Uploads to Qdrant Cloud
Shows you 3 example search results

⏳ This takes 1-2 minutes - be patient!

🚀 Step 5: Run the Chatbot
Option A: Terminal (Simple)
python chat.py
Type questions and chat! Type exit to quit.
Option B: Web Interface (Recommended) ⭐
streamlit run app.py
Your browser will open at http://localhost:8501 with a beautiful chat interface!


🔒 Security Tip (Advanced)
Never share your API keys! For real projects, use environment variables

Happy coding! 🚀

