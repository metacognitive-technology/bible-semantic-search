# AI Bible Semantic Search

A fully local, privacy-respecting semantic search engine for the Bible, powered by AI embeddings (`all-MiniLM-L6-v2`) and Flask. It supports finding verses based on meaning ("vibes", concepts, or emotions) rather than just keyword matching, and calculates the mathematical translation drift between the KJV, NKJV, and NIV versions.

## Features
* **Semantic Search:** Type queries like "promises kept" or "finding calmness in a storm" to find conceptually related verses.
* **Exact Reference Lookup:** Standard Bible-Gateway style lookups like `John 3:16-18`.
* **Multi-Version Compare:** Instantly cross-reference between the KJV, NKJV, and NIV.
* **Translation Similarity Score:** Calculates the mathematical semantic similarity between two different translations of the same verse.
* **100% Local:** No cloud API keys required. Runs entirely on your local CPU (designed for Raspberry Pi).

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Download raw Bible texts:**
   Run the included downloader scripts to automatically fetch the JSON database files for each translation from GitHub:
   ```bash
   python3 dl_kjv.py
   python3 dl_nkjv.py
   python3 dl_niv.py
   ```

3. **Run the AI Indexers:**
   This reads every verse and uses the AI model to calculate its mathematical vector coordinate. *(Note: This can take several minutes to an hour depending on your CPU).*
   ```bash
   python3 indexer.py
   python3 indexer_nkjv.py
   python3 indexer_niv.py
   ```

4. **Start the Web App:**
   ```bash
   python3 app.py
   ```
   Access the UI at `http://localhost:5000`.
