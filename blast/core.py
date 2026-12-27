"""Core graph logic for dependency blast-radius analysis.

Convention: an edge  A -> B  means  "A depends on B".
If B has a problem, every node that can REACH B (its ancestors) may be affected.
"""
import csv, json, re
import networkx as nx

# ---------------------------------------------------------------- loading
def build_graph(edges, nodes=()):
    G = nx.DiGraph()
    G.add_nodes_from(nodes)
    for a, b in edges:
        a, b = str(a).strip(), str(b).strip()
        if a and b and a != b:
            G.add_edge(a, b)
    return G

def _edges_csv(text):
    rows = csv.reader(text.splitlines())
    out = []
    for r in rows:
        if len(r) >= 2 and r[0].strip().lower() not in ("package", "source", "from"):
            out.append((r[0], r[1]))
    return out

def _edges_json(text):
    d = json.loads(text)
    if isinstance(d, dict) and "edges" in d:
        return [tuple(e[:2]) if isinstance(e, list) else (e["from"], e["to"]) for e in d["edges"]]
    if isinstance(d, dict):                       # {"A": ["B","C"], ...}
        return [(k, v) for k, vs in d.items() for v in vs]
    raise ValueError("Unsupported JSON layout")

def _edges_package_json(text, root=None):
    d = json.loads(text)
    root = root or d.get("name", "my-app")
    deps = list(d.get("dependencies", {}))
    return [(root, x) for x in deps]

def _edges_package_lock(text):
    d = json.loads(text)
    edges = []
    pk = d.get("packages")
    if pk:                                         # lockfile v2/v3
        def nm(path): return path.split("node_modules/")[-1] if path else d.get("name", "root")
        for path, info in pk.items():
            for dep in info.get("dependencies", {}):
                edges.append((nm(path), dep))
    else:                                          # lockfile v1
        def walk(name, node):
            for dep, sub in node.get("dependencies", {}).items():
                edges.append((name, dep)); walk(dep, sub)
        walk(d.get("name", "root"), d)
    return edges

def _edges_requirements(text, root="my-app"):
    edges = []
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if line and not line.startswith("-"):
            name = re.split(r"[=<>!~\[; ]", line)[0]
            if name:
                edges.append((root, name))
    return edges

def load_graph(filename, text):
    """Pick a parser from the file name. Returns a DiGraph."""
    low = filename.lower()
    if low.endswith("package-lock.json"):
        e = _edges_package_lock(text)
    elif low.endswith("package.json"):
        e = _edges_package_json(text)
    elif "requirements" in low and low.endswith(".txt"):
        e = _edges_requirements(text)
    elif low.endswith(".json"):
        e = _edges_json(text)
    else:
        e = _edges_csv(text)
    return build_graph(e)

# ------------------------------------------------------------ blast radius
def blast_radius(G, target, with_paths=True):
    """Everything that (transitively) depends on `target`."""
    if target not in G:
        raise KeyError(target)
    R = G.reverse(copy=False)
    depth = nx.single_source_shortest_path_length(R, target)
    depth.pop(target)
    res = {
        "target": target,
        "affected": sorted(depth, key=lambda n: (depth[n], n)),
        "n_affected": len(depth),
        "n_direct": sum(1 for d in depth.values() if d == 1),
        "max_depth": max(depth.values(), default=0),
        "avg_depth": (sum(depth.values()) / len(depth)) if depth else 0.0,
        "depth": depth,
    }
    if with_paths:                                 # shortest chain  affected -> ... -> target
        paths = nx.single_source_shortest_path(R, target)
        res["paths"] = {n: paths[n][::-1] for n in depth}
    return res

_chain_cache = {}
def longest_chain(G):
    """Length of the longest dependency chain in the graph (cached per graph object)."""
    key = id(G), G.number_of_edges()
    if key not in _chain_cache:
        H = G if nx.is_directed_acyclic_graph(G) else nx.condensation(G)
        _chain_cache[key] = max(1, nx.dag_longest_path_length(H))
    return _chain_cache[key]

W_DEFAULT = (0.5, 0.3, 0.2)
def score_terms(G, br):
    """The three normalised components, each in [0,1].
       reach  = log(1+A)/log(N)   (A = transitive dependents; log scale because reach is heavy-tailed)
       depth  = D / Dmax          (D = longest propagation chain from the target, Dmax = longest chain in the graph)
       direct = log(1+d)/log(N)   (d = direct dependents)"""
    import math
    L = math.log(max(G.number_of_nodes(), 2))
    return (math.log1p(br["n_affected"]) / L,
            br["max_depth"] / longest_chain(G),
            math.log1p(br["n_direct"]) / L)

def impact_score(G, target, weights=W_DEFAULT, br=None):
    """Estimated graph-based impact score in [0,100].  NOT a security-risk probability.
       score = 100 * (w1*reach + w2*depth + w3*direct)"""
    br = br or blast_radius(G, target, with_paths=False)
    t = score_terms(G, br)
    return 100.0 * sum(w * x for w, x in zip(weights, t))

def score_all(G, weights=W_DEFAULT):
    """Score every node. Returns {node: dict(metrics)}."""
    out = {}
    for n in G:
        br = blast_radius(G, n, with_paths=False)
        t = score_terms(G, br)
        out[n] = {"direct": br["n_direct"], "transitive": br["n_affected"],
                  "max_depth": br["max_depth"], "avg_depth": br["avg_depth"],
                  "t_reach": t[0], "t_depth": t[1], "t_direct": t[2],
                  "score": 100.0 * sum(w * x for w, x in zip(weights, t))}
    return out

def band_from_percentile(p):
    """p = share of packages with a LOWER-OR-EQUAL score (0..1)."""
    return "Critical" if p >= .99 else "High" if p >= .95 else "Moderate" if p >= .80 else "Low"
