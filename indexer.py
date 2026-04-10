import json
import numpy as np
from sentence_transformers import SentenceTransformer
import os
import time

print("Loading AI model (all-MiniLM-L6-v2)...")
model = SentenceTransformer('all-MiniLM-L6-v2')

print("Loading King James Bible data...")
try:
    with open('kjv.json', 'r', encoding='utf-8-sig') as f:
        books = json.load(f)
except Exception as e:
    print(f"Error loading kjv.json: {e}")
    exit(1)

verses = []
texts = []
for book in books:
    book_name = book['name']
    for c_idx, chapter in enumerate(book['chapters']):
        for v_idx, verse_text in enumerate(chapter):
            verses.append({
                'book': book_name,
                'chapter': c_idx + 1,
                'verse': v_idx + 1,
                'text': verse_text,
                'reference': f"{book_name} {c_idx + 1}:{v_idx + 1}"
            })
            texts.append(verse_text)

print(f"Loaded {len(verses)} verses.")
print("Starting semantic encoding... (This might take an hour or two on a Raspberry Pi)")

start_time = time.time()
embeddings = model.encode(texts, batch_size=16, show_progress_bar=True)
print(f"Encoding complete in {time.time() - start_time:.2f} seconds.")

print("Saving vectorized data to disk...")
np.save('embeddings.npy', embeddings)
with open('verses.json', 'w') as f:
    json.dump(verses, f)

print("Indexing completely finished!")
