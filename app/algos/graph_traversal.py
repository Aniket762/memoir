'''
Global Page Rank over Memory Graph

Design Descision:
DFS is iterative with explicit stack to avoid blowing python's 
recursion limit, failure mode on big graphs
'''
from __future__ import annotations

from collections import deque
from collections.abc import Mapping, Sequence

from app.algos.pagerank import personalized_pagerank

def bfs(
    adjacency: Mapping[str, Sequence[tuple[str,float]]],
    seeds: Sequence[str],
    max_hops: int,
)-> dict[str,int]:
    '''
    Breadth first expansion. Returns {node: hop distance from nearest seed}
    '''
    dist: dict[str,int] = {s:0 for s in seeds}
    queue: deque[str] = deque(seeds)
    while queue:
        node = queue.popleft()
        if dist[node] >= max_hops:
            continue

        for nbr, _w in adjacency.get(node,()):
            if nbr not in dist:
                dist[nbr] = dist[node]+1
                queue.append(nbr)

    return dist

def dfs(
    adjacency: Mapping[str,Sequence[tuple[str,float]]],
    start: str
)-> list[str]:
    visited: list[str] = []
    seen:set[str] = set()
    stack: list[str] = [start]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        visited.append(node)

        for nbr, _w in reversed(list(adjacency.get(node,)())):
            if nbr not in seen:
                stack.append(nbr)
    return visited


def global_pagerank(
        nodes: Sequence[str],
        adjacency: Mapping[str, Sequence[tuple[str,float]]],
        alpha: float = 0.85,
)-> dict[str,float]:
    '''
    query independent importance
    '''
    if not nodes:
        return{}
    uniform = {n: 1.0 for n in nodes}
    return personalized_pagerank(list(nodes), adjacency, seeds=uniform, alpha=alpha)

