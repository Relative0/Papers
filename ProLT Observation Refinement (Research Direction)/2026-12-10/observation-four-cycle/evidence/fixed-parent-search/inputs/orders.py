"""Transitive closure and the least order identifying a pair (reject further identifications)."""
def closure(vertices, edges):
    up = {u:set() for u in vertices}
    for u,v in edges:
        up[u].add(v)
    for k in vertices:
        for u in vertices:
            if k in up[u]:
                up[u].update(up[k])
    return {(u,v) for u in vertices for v in up[u]}

def quotient(vertices, edges, a, b):
    image = {v:(a if v == b else v) for v in vertices}
    labels = sorted(set(image.values()))
    rel = closure(labels, {(image[u],image[v]) for u,v in edges if image[u]!=image[v]})
    return labels, None if any(u==v for u,v in rel) else rel
