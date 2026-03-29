#!/usr/bin/env python3
"""Inverted index for full-text search with TF-IDF ranking."""
import sys, math, re
from collections import defaultdict, Counter

def tokenize(text): return re.findall(r"\b[a-z]+\b", text.lower())

STOP = {"the","a","an","is","are","was","were","be","been","being","have","has","had",
        "do","does","did","will","would","could","should","may","might","shall","can",
        "to","of","in","for","on","with","at","by","from","as","into","about","it","its"}

class InvertedIndex:
    def __init__(self):
        self.index = defaultdict(dict)  # term -> {doc_id: tf}
        self.docs = {}; self.doc_lengths = {}

    def add(self, doc_id, text, metadata=None):
        tokens = [t for t in tokenize(text) if t not in STOP and len(t) > 1]
        self.docs[doc_id] = {"text": text, "meta": metadata or {}}
        tf = Counter(tokens); self.doc_lengths[doc_id] = len(tokens)
        for term, count in tf.items(): self.index[term][doc_id] = count / len(tokens)

    def search(self, query, top_k=10):
        terms = [t for t in tokenize(query) if t not in STOP]
        if not terms: return []
        scores = defaultdict(float); N = len(self.docs)
        for term in terms:
            if term not in self.index: continue
            df = len(self.index[term]); idf = math.log(N / df) if df > 0 else 0
            for doc_id, tf in self.index[term].items():
                scores[doc_id] += tf * idf
        results = sorted(scores.items(), key=lambda x: -x[1])[:top_k]
        return [(doc_id, score, self.docs[doc_id]) for doc_id, score in results]

    def boolean_search(self, query):
        terms = tokenize(query)
        if not terms: return set()
        result = set(self.index.get(terms[0], {}).keys())
        for term in terms[1:]: result &= set(self.index.get(term, {}).keys())
        return result

    def stats(self):
        return f"Documents: {len(self.docs)}, Terms: {len(self.index)}, Avg length: {sum(self.doc_lengths.values())/max(len(self.docs),1):.0f}"

def main():
    print("=== Inverted Index ===\n")
    idx = InvertedIndex()
    docs = [
        (1, "Python is a great programming language for data science"),
        (2, "Machine learning uses Python and mathematics"),
        (3, "JavaScript is popular for web development"),
        (4, "Data structures and algorithms are fundamental"),
        (5, "Python machine learning with neural networks"),
        (6, "Web development with React and JavaScript frameworks"),
        (7, "Database systems and query optimization"),
        (8, "Distributed computing and cloud infrastructure"),
    ]
    for doc_id, text in docs: idx.add(doc_id, text)
    print(f"{idx.stats()}\n")
    queries = ["python machine learning", "web development", "data structures"]
    for q in queries:
        print(f"Search: '{q}'")
        for doc_id, score, doc in idx.search(q, top_k=3):
            print(f"  [{doc_id}] {score:.4f} - {doc['text'][:60]}")
        print()
    print(f"Boolean 'python AND learning': {idx.boolean_search('python learning')}")

if __name__ == "__main__": main()
