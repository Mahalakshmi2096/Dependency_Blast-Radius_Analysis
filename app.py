"""Dependency Blast-Radius Mapper  –  run:  python app.py   then open http://127.0.0.1:5000"""
import os
from flask import Flask, jsonify, render_template, request
from blast import load_graph, blast_radius, score_all, band_from_percentile

app = Flask(__name__)
STATE = {"G": None, "scores": None, "name": None}
FULL_GRAPH_LIMIT = 400          # draw the whole graph only if it is small

def set_graph(G, name):
    STATE.update(G=G, name=name, scores=score_all(G))
    vals = sorted(v["score"] for v in STATE["scores"].values()); STATE["sorted"] = vals

def percentile(score):
    import bisect
    return bisect.bisect_right(STATE["sorted"], score) / len(STATE["sorted"])

def load_named(name):
    path = {"sample": "data/sample_edges.csv", "npm": "data/npm_edges.csv"}[name]
    set_graph(load_graph(path, open(path).read()), name)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/graph")
def api_graph():
    G = STATE["G"]
    out = {"name": STATE["name"], "n_nodes": G.number_of_nodes(), "n_edges": G.number_of_edges(),
           "packages": sorted(G.nodes), "full": None}
    if G.number_of_nodes() <= FULL_GRAPH_LIMIT:
        out["full"] = {"nodes": list(G.nodes), "edges": [[a, b] for a, b in G.edges]}
    return jsonify(out)

@app.route("/api/blast")
def api_blast():
    pkg = request.args.get("pkg", "")
    G = STATE["G"]
    if pkg not in G:
        return jsonify({"error": f"'{pkg}' is not in the graph"}), 404
    br = blast_radius(G, pkg)
    sc = STATE["scores"][pkg]
    p = percentile(sc["score"])
    edges = set()
    for path in br["paths"].values():             # edges that lie on the shortest chains
        edges.update(zip(path, path[1:]))
    return jsonify({
        "target": pkg, "n_affected": br["n_affected"], "n_direct": br["n_direct"],
        "max_depth": br["max_depth"], "avg_depth": round(br["avg_depth"], 2),
        "score": round(sc["score"], 1), "percentile": round(100 * p, 1), "band": band_from_percentile(p),
        "reach_pct": round(100 * br["n_affected"] / max(1, G.number_of_nodes() - 1), 1),
        "affected": [{"name": n, "depth": br["depth"][n], "path": br["paths"][n]} for n in br["affected"]],
        "edges": [list(e) for e in edges],
    })

@app.route("/api/top")
def api_top():
    n = int(request.args.get("n", 10))
    top = sorted(STATE["scores"].items(), key=lambda kv: -kv[1]["score"])[:n]
    return jsonify([{"name": k, "score": round(v["score"], 1), "transitive": v["transitive"]} for k, v in top])

@app.route("/api/upload", methods=["POST"])
def api_upload():
    f = request.files.get("file")
    if not f:
        return jsonify({"error": "no file"}), 400
    try:
        G = load_graph(f.filename, f.read().decode("utf-8", "ignore"))
        if G.number_of_edges() == 0:
            raise ValueError("no dependency relationships found in this file")
    except Exception as e:
        return jsonify({"error": f"Could not read file: {e}"}), 400
    set_graph(G, f.filename)
    return jsonify({"ok": True})

@app.route("/api/load/<name>", methods=["POST"])
def api_load(name):
    if name not in ("sample", "npm"):
        return jsonify({"error": "unknown dataset"}), 404
    load_named(name)
    return jsonify({"ok": True})

load_named("sample")
if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", 5000)))
