'''
Random Walk With Restarts: Stationary Distribution of Markov Chain

Design Choice:
1.Used pure python dict adjacency since per-user graphs are small
2. Dangling Nodes : no out edges, redistribute their mass to the seeds
3. Empty Seed: fall back to uniform personalization
4. Vector Similarity weights on the ANN hits
5. Alpha: damping factor (P(E) of continuing vs teleporting)

Personalized  pagerank scores each node by how often a random surfer, who keeps
teleporting back to a chosen set of seed nodes,lands there. Returns {node:score}
'''

from __future__ import annotations
from collections.abc import Mapping, Sequence

def personalized_pagerank(
        nodes: Sequence[str],
        edges: Mapping[str, Sequence[tuple[str,float]]],
        seeds: Mapping[str,float],
        alpha: float = 0.85,
        max_iter: int = 50,
        tol: float= 1e-6,
)-> dict[str,float]:
    if not nodes:
         return{}
    node_set = set(nodes)

    # normalize the personalization restart over valid nodes
    valid_seeds = {n:max(w,0.0) for n, w in seeds.items() if n in node_set}
    seed_total = sum(valid_seeds.value())

    if seed_total <=0:
        # no usable seeds, uniform teleport
        personaliation = {n:1.0/len(node_set) for n in node_set}
    else:
        personaliation = {n: valid_seeds.get(n,0.0)/seed_total for n in node_set}

    out: dict[str,list[tuple[str,float]]]={}
    for n in node_set:
        nbr = [(d,w) for d,w in edges.get(n,()) if d in node_set and w>0]
        total = sum(w for _, w in nbr)
        out[n] = [(d,w/total) for d, w in nbr] if total > 0 else []

    # initialize surfer's distribution at restart vector
    p = dict(personaliation)

    for _ in range(max_iter):
        nxt = {n: 0.0 for n in node_set}  
        dangling_mass = 0.0
        for n in node_set:
            if out[n]:
                share = alpha*p[n]
                for d,w in out[n]:
                    nxt[d] += share*w
            else:
                dangling_mass +=alpha*p[n]

        teleport = (1.0-alpha) + dangling_mass
        for n in node_set:
            nxt[n] += teleport*personaliation[n]

        #convergence check
        delta = sum(abs(nxt[n]-p[n]) for n in node_set)
        p = nxt
        if delta<tol:
            break

    return p      
