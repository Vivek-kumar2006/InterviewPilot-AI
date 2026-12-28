import os, json, math, re, hashlib
from collections import Counter
from corpus import documents

docs = {d['id']: d for d in documents()}
version = hashlib.sha256(json.dumps(docs,sort_keys=True).encode()).hexdigest()[:16]

def words(text):
    return set(re.findall('[a-z0-9_]{3,}', text.lower())) - set(
        'the and for from with that this are will which can not when then its argument object return returns'.split())

terms = {k:words(k+' '+v['body']) for k,v in docs.items()}
counts = Counter(w for ws in terms.values() for w in ws)
index = cache = None

def initialize():
    global index,cache
    if os.getenv('REDIS_URL'):
        import redis
        cache = redis.from_url(os.environ['REDIS_URL'])
    if os.getenv('CHROMA_PATH'):
        import chromadb
        index = chromadb.PersistentClient(path=os.environ['CHROMA_PATH']).get_or_create_collection('pilot-'+version)
        missing = sorted(set(docs)-set(index.get(include=[])['ids']))
        for i in range(0,len(missing),64):
            ids = missing[i:i+64]
            index.upsert(ids=ids, documents=[k+' '+docs[k]['body'] for k in ids],
                         metadatas=[{'domain':docs[k]['domain']} for k in ids])

def search(query, domain):
    if index is not None:
        return index.query(query_texts=[query],where={'domain':domain},n_results=5)['ids'][0]
    q = words(query)
    # Try regular plurals for words missing from the corpus vocabulary.
    q.update(w+'s' for w in list(q) if w.isalpha() and w not in counts)
    def rank(k):
        return sum(math.log(len(docs)/counts[w]) for w in terms[k]&q)/len(terms[k])**.4
    return sorted((k for k in docs if docs[k]['domain']==domain),key=rank,reverse=True)[:5]

def cached_question(topic,level,focus,generate):
    # Reuse questions only. Never share answers or grades.
    if cache is None or index is None:
        return generate()

    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
    import numpy as np
    vec = np.asarray(DefaultEmbeddingFunction()([focus])[0])
    key = f'pilot:{version}:{topic}:{level}'
    for row in cache.lrange(key,0,9):
        old,question = json.loads(row)
        if np.dot(old,vec)/(np.linalg.norm(old)*np.linalg.norm(vec)+1e-10) >= .94:
            return question
    result = generate()
    cache.pipeline().lpush(key,json.dumps([vec.tolist(),result])).ltrim(key,0,9).expire(key,86400).execute()
    return result
