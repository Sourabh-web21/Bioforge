"""Transparent lexical retrieval; scores indicate similarity, not entailment."""

from collections import Counter
import math
import re

from pydantic import BaseModel, ConfigDict, Field

from .evidence import corpus

STOPWORDS = frozenset('a an and are as at be by can did do does for from has have how in is it of on or the their this to under was what when where which with'.split())


def tokens(text):
    return [word for word in re.findall(r'[a-z0-9]+', text.lower()) if word not in STOPWORDS]


class RetrievalRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    query: str = Field(min_length=1, max_length=300)
    limit: int = Field(default=3, ge=1, le=10)


def rank(query, documents, method='BM25', limit=3):
    terms = set(tokens(query))
    counts = [Counter(tokens(document['title'] + ' ' + document['text'])) for document in documents]
    length = [sum(count.values()) for count in counts]
    average = sum(length) / len(length) if length else 1
    frequency = Counter(term for count in counts for term in count)
    results = []
    if method not in ('BM25', 'token_overlap'):
        raise ValueError('Unsupported retrieval method')
    for document, count, size in zip(documents, counts, length):
        overlap = terms & count.keys()
        if method == 'token_overlap':
            score = float(len(overlap))
        else:
            score = sum(math.log(1 + (len(documents) - frequency[term] + .5) / (frequency[term] + .5)) *
                        count[term] * 2.2 / (count[term] + 1.2 * (.25 + .75 * size / average)) for term in overlap)
        if score > 0:
            results.append({'id': document['id'], 'title': document['title'], 'score': score,
                            'text': document['text'], 'sources': document['sources'],
                            'locator': document['locator'], 'semantic_scope': document['semantic_scope']})
    return sorted(results, key=lambda row: (-row['score'], row['id']))[:limit]


def retrieve(payload):
    request = RetrievalRequest.model_validate(payload)
    evidence = corpus()
    return {'status': 'retrieved', 'query': request.query,
            'results': rank(request.query, evidence['documents'], limit=request.limit),
            'corpus_sha256': evidence['corpus_sha256'], 'method': 'BM25',
            'scope': 'Pinned approved evidence only. Similarity scores are not probabilities or proof of claim support.'}
