'''
find near-duplicate memories cheaply, then confirm semantically.
cheap approx filter first, precise but costly judge second

w/o dedup the store fills w restatements of one fact, bloating
retrieval and skewing grap h ranking
'''

from __future__ import annotations

from dataclasses import dataclass

from app.algos.minhash_lsh import LSHIndex, estimated_jaccard, minhash_signature
from app.algos.union_find import UnionFind

@dataclass
class DedupItem:
    # one candidate for dedup
    memory_id: str 
    content: str 
    embedding: list[float]

def _cosine(a:list[float], b:list[float]) -> float:
    dot = sum(x*y for x,y in zip(a,b))
    na = sum(x*x for x in a)**0.5
    nb = sum(x*x for x in b) **0.5
    return 0.0 if na==0 or nb==0 else dot/(na*nb)

def cluster_duplicates(
        items: list[DedupItem],
        embed_threshold: float = 0.86,
        jaccard_floor: float =0.2
)-> list[list[str]]:
    if len(items)<2:
        return [[it.memory_id] for it in items]

    # lsh shortlist
    index = LSHIndex()
    sigs = {it.memory_id: minhash_signature(it.content) for it in items}
    for it in items:
        index.add(it.memory_id, sigs[it.memory_id])

    candidate_pairs = index.candidate_pairs([it.memory_id for it in items])
    by_id = {it.memory_id: it for it in items}

    # confirm with embeddings, cluster with union-find
    uf = UnionFind()
    for it in items:
        uf.add(it.memory_id)

    for pair in candidate_pairs:
        a,b = tuple(pair)
        if estimated_jaccard(sigs[a],sigs[b]) <jaccard_floor:
            continue # minhash implies not similar enough, skip embed cost
        if _cosine(by_id[a].embedding, by_id[b].embedding) >= embed_threshold:
            uf.union(a,b)

    return list(uf.groups().values)