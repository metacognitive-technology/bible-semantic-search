import json
import numpy as np
from sentence_transformers import SentenceTransformer
import time
import os

print("Loading AI model (all-MiniLM-L6-v2)...")
model = SentenceTransformer('all-MiniLM-L6-v2')

print("Loading NKJV Bible data...")
try:
    with open('nkjv.json', 'r', encoding='utf-8-sig') as f:
        bible_data = json.load(f)
        books = bible_data.get('books', [])
except Exception as e:
    print(f"Error loading nkjv.json: {e}")
    exit(1)

verses = []
texts = []
for book in books:
    book_name = book['name']
    # the anada10 json has chapters inside books
    for c_idx, chapter in enumerate(book['chapters']):
        for v_obj in chapter.get('verses', []):
            v_idx = v_obj.get('num')
            verse_text = v_obj.get('text')
            verses.append({
                'book': book_name,
                'chapter': c_idx + 1,
                'verse': v_idx,
                'text': verse_text,
                'reference': f"{book_name} {c_idx + 1}:{v_idx}"
            })
            texts.append(verse_text)

print(f"Loaded {len(verses)} NKJV verses.")
print("Starting NKJV semantic encoding... (This might take ~10 mins)")

start_time = time.time()
embeddings = model.encode(texts, batch_size=16, show_progress_bar=True)
print(f"Encoding complete in {time.time() - start_time:.2f} seconds.")

print("Saving vectorized data to disk...")
np.save('nkjv_embeddings.npy', embeddings)
with open('nkjv_verses.json', 'w') as f:
    json.dump(verses, f)

print("NKJV Indexing completely finished!")
