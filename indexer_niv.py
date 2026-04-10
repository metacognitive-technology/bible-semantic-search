import json
import numpy as np
from sentence_transformers import SentenceTransformer
import time
import os

print("Loading AI model (all-MiniLM-L6-v2)...")
model = SentenceTransformer('all-MiniLM-L6-v2')

print("Loading NIV Bible data...")
try:
    with open('niv_raw.json', 'r', encoding='utf-8') as f:
        books = json.load(f)
except Exception as e:
    print(f"Error loading niv_raw.json: {e}")
    exit(1)

verses = []
texts = []
for book in books:
    book_name = book.get('book', 'Unknown')
    for chapter in book.get('chapters', []):
        c_num = chapter.get('chapter', '1')
        for verse in chapter.get('verses', []):
            v_num = verse.get('verse', '1')
            verse_text = verse.get('text', '')
            verses.append({
                'book': book_name,
                'chapter': int(c_num) if str(c_num).isdigit() else c_num,
                'verse': int(v_num) if str(v_num).isdigit() else v_num,
                'text': verse_text,
                'reference': f"{book_name} {c_num}:{v_num}"
            })
            texts.append(verse_text)

print(f"Loaded {len(verses)} NIV verses.")
print("Starting NIV semantic encoding... (This might take ~10 mins)")

start_time = time.time()
embeddings = model.encode(texts, batch_size=16, show_progress_bar=True)
print(f"Encoding complete in {time.time() - start_time:.2f} seconds.")

print("Saving vectorized data to disk...")
np.save('niv_embeddings.npy', embeddings)
with open('niv_verses.json', 'w') as f:
    json.dump(verses, f)

print("NIV Indexing completely finished!")
