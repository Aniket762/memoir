'''
DSU for clustering duplicate memories

Dedup produces many pairwise duplicate signals. Grouping the similar memories
which we refer as clusters. We add edges as we discover, without rebuilding the graph
fits an online dedup pipeline
'''

from __future__ import annotations

class UnionFind:
    def __init__(self)->None:
        self._parent: dict[str,str]={}
        self._rank: dict[str,int] = {}

    def add(self,x:str)-> None:
        if x not in self._parent:
            self._parent[x]=x
            self._rank[x]=0

    def find(self, x:str)-> str:
        self.add(x)
        root = x 
        while self._parent[root]!=root:
            root = self._parent[root]

        # path compression
        while self._parent[x]!=root:
            self._parent[x],x = root,self._parent[x]

        return root

    def union(self, a:str,b:str)-> None:
        rootA,rootB = self.find(a),self.find(b)
        if rootA==rootB:
            return

        if self._rank[rootA]<self._rank[rootB]:
            rootA,rootB= rootB,rootA

        self._parent[rootB]=rootA

        if self._rank[rootA]==self._rank[rootB]:
            self._rank[rootA]+=1

    def groups(self)->dict[str,list[str]]:
        clusters: dict[str,list[str]]={}
        for x in self._parent:
            clusters.setdefault(self.find(x),[]).append(x)
        return clusters