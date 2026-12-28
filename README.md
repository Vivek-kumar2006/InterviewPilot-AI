# InterviewPilot AI

The first two stages provide a Python knowledge corpus and domain-specific retrieval for an adaptive interview coach.

## Try local search

Run these commands from the repository root with Python 3.13. Lexical search uses only the standard library.

```sh
python corpus.py
python -c "import retrieval as r; print(r.search('Compare two floats within a tolerance', 'Algorithms'))"
```

Search returns five reference IDs. Look up each ID in `retrieval.docs` for the excerpt and documentation URL. The corpus is generated from selected standard-library docstrings and varies by Python version and platform.

## Enable vector search and question caching

Install the project dependencies in a virtual environment with `python -m pip install -r requirements.txt`. Set `CHROMA_PATH` to a writable directory such as `.chroma` and optionally set `REDIS_URL` to a running Redis instance. Call `retrieval.initialize()` once before searching. The first run downloads the embedding model and indexes the corpus.

With both services enabled, `cached_question(topic, level, focus, generate)` reuses questions when focus similarity reaches 0.94 for the same corpus, topic and level. It retains up to ten entries per key and resets the one-day expiry on each write. The generator is a zero-argument function returning question text.

The interview agents, web application and evaluation suite are planned for subsequent commits.
