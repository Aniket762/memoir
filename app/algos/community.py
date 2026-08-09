'''
Group memorie into topics via Label Propagation

Once memories are linked in the graph, we want to discover topic clusters without manual labels.
Dense groups converge on a shared label and those labels are communities.

LPA is non-linear, we sweep nodes in sorted order, break ties by label id for results.

TODO: Louvain for cluster quality
'''

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping,Sequence

def label_propagation(
        nodes:Sequence[str],
        adjacency: Mapping[str, Sequence[tuple[str,float]]],
        max_iter:int = 20,
        )-> dict[str,str]:

    if not nodes:
        return {}

    labels: dict[str,str]={node: node for node in nodes}
    node_order=sorted(nodes)

    for _ in range(max_iter):
        changed = False
        for node in node_order:
            nbrs = adjacency.get(node,())
            if not nbrs:
                continue

            # tally nbr labels by summed edge wight
            weight_by_label:dict[str,float]= defaultdict(float)
            for nbr,wt in nbrs:
                if nbr in labels:
                    weight_by_label[labels[nbr]]+=wt

            if not weight_by_label:
                continue

            best=max(weight_by_label.items(),key=lambda kv:(kv[1],_neg_str(kv[0])))
            if labels[node]!=best[0]:
                labels[node]=best[0]
                changed=True

        if not changed:
            break

    return labels

def _neg_str(s:str)-> tuple[int,...]:
    return tuple(-ord(c) for c in s)

def communities(labels: Mapping[str,str])-> dict[str,list[str]]:
    # invert {node:label} into {labels: [members....]}
    out: dict[str,list[str]] = defaultdict(list)
    for node, label in labels.items():
        out[label].append(node)
    return dict(out)
    