#!/usr/bin/env python3
"""Inverted index — boolean search with AND, OR, NOT."""
import re, sys
from collections import defaultdict

class InvertedIndex:
    def __init__(self):
        self.index = defaultdict(set); self.docs = {}
    def _tokenize(self, text): return set(re.findall(r'\w+', text.lower()))
    def add(self, doc_id, text):
        self.docs[doc_id] = text
        for token in self._tokenize(text): self.index[token].add(doc_id)
    def search_term(self, term): return self.index.get(term.lower(), set())
    def search_and(self, *terms):
        result = None
        for t in terms:
            s = self.search_term(t)
            result = s if result is None else result & s
        return result or set()
    def search_or(self, *terms):
        result = set()
        for t in terms: result |= self.search_term(t)
        return result
    def search_not(self, term):
        return set(self.docs.keys()) - self.search_term(term)
    def search(self, query):
        parts = query.split(); result = None; op = "AND"; negate = False
        for part in parts:
            if part.upper() == "AND": op = "AND"; continue
            if part.upper() == "OR": op = "OR"; continue
            if part.upper() == "NOT": negate = True; continue
            s = self.search_term(part)
            if negate: s = set(self.docs.keys()) - s; negate = False
            if result is None: result = s
            elif op == "AND": result &= s
            elif op == "OR": result |= s
        return result or set()

if __name__ == "__main__":
    idx = InvertedIndex()
    docs = {1: "the quick brown fox", 2: "the lazy brown dog", 3: "quick fox jumps high",
            4: "the dog sleeps all day", 5: "brown fox and brown dog"}
    for did, text in docs.items(): idx.add(did, text)
    queries = ["brown AND fox", "dog OR fox", "brown NOT dog", "quick", "the AND NOT lazy"]
    for q in queries:
        results = idx.search(q)
        print(f"  '{q}' -> {sorted(results)} = {[docs[d][:30] for d in sorted(results)]}")
