from flask import Flask, request, jsonify, render_template
import json
import numpy as np
from sentence_transformers import SentenceTransformer
import os
import re

app = Flask(__name__)

model = None

# Store data for different versions
bible_data = {
    'kjv': {'embeddings': None, 'verses': None},
    'nkjv': {'embeddings': None, 'verses': None},
    'niv': {'embeddings': None, 'verses': None}
}

def load_data():
    global model
    if model is None:
        try:
            model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            pass

    for ver in ['kjv', 'nkjv', 'niv']:
        if bible_data[ver]['embeddings'] is None or bible_data[ver]['verses'] is None:
            emb_file = f'{ver}_embeddings.npy' if ver != 'kjv' else 'embeddings.npy'
            verse_file = f'{ver}_verses.json' if ver != 'kjv' else 'verses.json'
            
            if os.path.exists(emb_file) and os.path.exists(verse_file):
                try:
                    raw_emb = np.load(emb_file)
                    with open(verse_file, 'r') as f:
                        verses = json.load(f)
                    norms = np.linalg.norm(raw_emb, axis=1, keepdims=True)
                    bible_data[ver]['embeddings'] = raw_emb / norms
                    bible_data[ver]['verses'] = verses
                    print(f"{ver.upper()} loaded successfully!")
                except Exception as e:
                    print(f"Error loading {ver.upper()}: {e}")

def parse_reference(query):
    match = re.match(r"^\s*([\d]?\s*[A-Za-z\s]+)\s+(\d+):(\d+)(?:\s*-\s*(\d+))?\s*$", query)
    if match:
        book = match.group(1).strip().lower()
        chapter = int(match.group(2))
        verse_start = int(match.group(3))
        verse_end = int(match.group(4)) if match.group(4) else verse_start
        return book, chapter, verse_start, verse_end
    return None

def find_exact_verses(db_verses, query):
    parsed = parse_reference(query)
    results = []
    
    if parsed:
        p_book, p_chapter, p_vstart, p_vend = parsed
        for idx, v in enumerate(db_verses):
            if v['book'].lower() == p_book and v['chapter'] == p_chapter:
                try:
                    v_num = int(v['verse'])
                except:
                    v_num = -1
                
                if p_vstart <= v_num <= p_vend:
                    results.append({"verse": v, "score": 1.0, "idx": idx})
    else:
        q_lower = query.lower()
        for idx, v in enumerate(db_verses):
            if q_lower in v['reference'].lower() or q_lower in v['text'].lower():
                results.append({"verse": v, "score": 1.0, "idx": idx})
                if len(results) > 50:
                    break
    return results

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    load_data() 
    
    data = request.json
    query = data.get('query', '')
    mode = data.get('mode', 'semantic')
    version = data.get('version', 'kjv').lower()
    compare = data.get('compare', 'none').lower()
    
    if not query:
        return jsonify([])

    if version not in bible_data:
        return jsonify({"error": "Invalid primary version"}), 400
        
    db_pri = bible_data[version]
    if db_pri['embeddings'] is None or db_pri['verses'] is None:
        return jsonify({"error": f"Index not ready for {version.upper()}."}), 503

    if compare != 'none':
        if compare not in bible_data:
            return jsonify({"error": "Invalid comparison version"}), 400
        db_sec = bible_data[compare]
        if db_sec['embeddings'] is None or db_sec['verses'] is None:
            return jsonify({"error": f"Index not ready for {compare.upper()}."}), 503
            
        results = []
        if mode == 'exact':
            pri_results = find_exact_verses(db_pri['verses'], query)
            for r in pri_results:
                ref = r['verse']['reference']
                pri_idx = r['idx']
                sec_idx = next((i for i, v in enumerate(db_sec['verses']) if v['reference'].lower() == ref.lower()), None)
                if sec_idx is not None:
                    pri_v_emb = db_pri['embeddings'][pri_idx]
                    sec_v_emb = db_sec['embeddings'][sec_idx]
                    translation_sim = float(np.dot(pri_v_emb, sec_v_emb))
                    results.append({
                        "verse": r['verse'], 
                        "compare_text": db_sec['verses'][sec_idx]['text'],
                        "score": 1.0,
                        "sim_score": translation_sim
                    })
                else:
                    results.append({
                        "verse": r['verse'], 
                        "compare_text": f"Not found in {compare.upper()}",
                        "score": 1.0,
                        "sim_score": 0.0
                    })
        else:
            q_emb = model.encode([query])[0]
            q_norm = np.linalg.norm(q_emb)
            if q_norm > 0: q_emb = q_emb / q_norm
                
            similarities = np.dot(db_pri['embeddings'], q_emb)
            top_indices = np.argsort(similarities)[::-1][:20]
            
            for idx in top_indices:
                pri_verse = db_pri['verses'][idx]
                ref = pri_verse['reference']
                
                sec_idx = next((i for i, v in enumerate(db_sec['verses']) if v['reference'].lower() == ref.lower()), None)
                
                if sec_idx is not None:
                    pri_v_emb = db_pri['embeddings'][idx]
                    sec_v_emb = db_sec['embeddings'][sec_idx]
                    translation_sim = float(np.dot(pri_v_emb, sec_v_emb))
                    
                    results.append({
                        "verse": pri_verse,
                        "compare_text": db_sec['verses'][sec_idx]['text'],
                        "score": float(similarities[idx]),
                        "sim_score": translation_sim
                    })
                else:
                    results.append({
                        "verse": pri_verse,
                        "compare_text": f"Not found in {compare.upper()}",
                        "score": float(similarities[idx]),
                        "sim_score": 0.0
                    })
                    
        return jsonify(results)


    # Single version
    if mode == 'exact':
        return jsonify(find_exact_verses(db_pri['verses'], query))
    else:
        q_emb = model.encode([query])[0]
        q_norm = np.linalg.norm(q_emb)
        if q_norm > 0:
            q_emb = q_emb / q_norm
            
        similarities = np.dot(db_pri['embeddings'], q_emb)
        top_indices = np.argsort(similarities)[::-1][:20]
        
        results = []
        for idx in top_indices:
            results.append({
                "verse": db_pri['verses'][idx],
                "score": float(similarities[idx])
            })
        return jsonify(results)

if __name__ == '__main__':
    load_data()
    app.run(host='0.0.0.0', port=5000)
