"""Run all experiments -> results/*.csv, results/*.png, results/summary.md
Usage:  python experiments.py
"""
import os, time, random, itertools
import numpy as np, pandas as pd, networkx as nx
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from blast import load_graph, blast_radius, impact_score, score_all, longest_chain

random.seed(7); np.random.seed(7)
OUT = "results"; os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 130, "savefig.dpi": 220, "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
S = []   # lines for summary.md
def say(x=""): print(x); S.append(x)

# ----------------------------------------------------------- datasets
def synthetic_dag(n, m=3, seed=0):
    """Preferential-attachment dependency DAG: node i depends on up to m earlier nodes,
       chosen with probability proportional to (current dependents + 1)."""
    rng = random.Random(seed); G = nx.DiGraph(); G.add_node(0)
    targets = [0]                                  # urn: each node once + once per dependent
    for i in range(1, n):
        G.add_node(i)
        for d in set(rng.choice(targets) for _ in range(min(m, i))):
            G.add_edge(i, d); targets.append(d)
        targets.append(i)
    return G

G = load_graph("npm_edges.csv", open("data/npm_edges.csv").read())
N, E = G.number_of_nodes(), G.number_of_edges()
M = score_all(G)
df = pd.DataFrame.from_dict(M, orient="index"); df.index.name = "package"
df["pct"] = df["score"].rank(pct=True)
dl_path = "data/npm_downloads.csv"
if os.path.exists(dl_path):
    df = df.join(pd.read_csv(dl_path).set_index("package"))
df.sort_values("score", ascending=False).to_csv(f"{OUT}/all_packages_scores.csv")

# ---------------------------------------------- E1 dataset statistics
indeg = np.array([d for _, d in G.in_degree()]); outdeg = np.array([d for _, d in G.out_degree()])
scc_big = max(len(c) for c in nx.strongly_connected_components(G))
stats = {"Packages (nodes)": N, "Dependency links (edges)": E, "Avg. dependencies per package": round(E / N, 2),
         "Max direct dependents": int(indeg.max()), "Max dependencies of one package": int(outdeg.max()),
         "Packages with no dependents": int((indeg == 0).sum()), "Packages with no dependencies": int((outdeg == 0).sum()),
         "Longest dependency chain": longest_chain(G), "Is acyclic (DAG)": nx.is_directed_acyclic_graph(G),
         "Largest cycle group (SCC size)": scc_big, "Median transitive dependents": float(df.transitive.median()),
         "Max transitive dependents": int(df.transitive.max())}
pd.Series(stats, name="value").to_csv(f"{OUT}/table1_dataset_stats.csv")
say("## E1. Dataset statistics (real npm sample)")
for k, v in stats.items(): say(f"- {k}: {v}")

# -------------------------------------------------- E2 top-15 ranking
cols = ["direct", "transitive", "max_depth", "score"] + (["weekly_downloads"] if "weekly_downloads" in df else [])
top = df.sort_values("score", ascending=False).head(15)[cols].round(2)
top["reach_%"] = (100 * top.transitive / (N - 1)).round(1)
top.to_csv(f"{OUT}/table2_top15_by_score.csv")
say("\n## E2. Top-15 packages by estimated impact score"); say(top.to_markdown())

# -------------------------------------- E3 distributions (Fig 1, Fig 2)
def ccdf(x):
    x = np.sort(np.asarray(x)); x = x[x > 0]; y = 1 - np.arange(len(x)) / len(x); return x, y
Gs = synthetic_dag(N, m=max(1, round(E / N)), seed=1)
syn_tr = [len(nx.ancestors(Gs, n)) for n in Gs]
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
for a, (x, name) in zip(ax, [(indeg, "Direct dependents"), (df.transitive.values, "Transitive dependents (blast radius)")]):
    xs, ys = ccdf(x); a.loglog(xs, ys, ".", ms=4, label="npm sample")
    if name.startswith("Trans"):
        xs2, ys2 = ccdf(syn_tr); a.loglog(xs2, ys2, ".", ms=4, alpha=.6, label="synthetic scale-free DAG")
        a.legend(frameon=False)
    a.set_xlabel(name); a.set_ylabel("P(X ≥ x)"); a.set_title(name.split(" (")[0] + " – CCDF")
plt.tight_layout(); plt.savefig(f"{OUT}/fig1_distributions.png"); plt.close()
heavy = (df.transitive >= 10).mean() * 100; one = (df.transitive == 0).mean() * 100
say(f"\n## E3. Distribution\n- {one:.1f}% of packages have no dependents; only {heavy:.1f}% affect 10 or more packages (heavy-tailed).")

fig, ax = plt.subplots(figsize=(5.2, 3.8))
ax.hist(df.score, bins=60, color="#3b6fb6"); ax.set_yscale("log")
ax.set_xlabel("Estimated impact score (0–100)"); ax.set_ylabel("Number of packages (log)")
ax.set_title("Impact-score distribution"); plt.tight_layout(); plt.savefig(f"{OUT}/fig2_score_hist.png"); plt.close()

# ----------------------- E4 hub-targeted vs random failure (Fig 3)
anc = {n: nx.ancestors(G, n) | {n} for n in G}          # failed node + everything it can break
def covered(S_):
    u = set()
    for s in S_: u |= anc[s]
    return len(u) / N * 100
nodes = list(G); K = 25
rank_score = list(df.sort_values("score", ascending=False).index)
rank_in = [n for n, _ in sorted(G.in_degree(), key=lambda x: -x[1])]
rank_tr = list(df.sort_values("transitive", ascending=False).index)
greedy, cur, covset = [], set(), set()
for _ in range(K):
    best = max((n for n in nodes if n not in cur), key=lambda n: len(anc[n] - covset))
    cur.add(best); covset |= anc[best]; greedy.append(best)
rnd = np.zeros(K); T = 100
for _ in range(T):
    pick = random.sample(nodes, K)
    rnd += [covered(pick[:k]) for k in range(1, K + 1)]
rnd /= T
rem = pd.DataFrame({"k": range(1, K + 1),
    "random_%": rnd, "top_direct_dependents_%": [covered(rank_in[:k]) for k in range(1, K + 1)],
    "top_impact_score_%": [covered(rank_score[:k]) for k in range(1, K + 1)],
    "greedy_best_%": [covered(greedy[:k]) for k in range(1, K + 1)]}).round(2)
rem.to_csv(f"{OUT}/table3_failure_strategies.csv", index=False)
fig, ax = plt.subplots(figsize=(5.6, 3.8))
for c, l, st in [("random_%", "Random failures (mean of 100)", "--"), ("top_direct_dependents_%", "Top by direct dependents", "-"),
                 ("top_impact_score_%", "Top by impact score", "-"), ("greedy_best_%", "Greedy best (upper bound)", ":")]:
    ax.plot(rem.k, rem[c], st, label=l)
ax.set_xlabel("Number of failed packages (k)"); ax.set_ylabel("% of ecosystem affected")
ax.legend(frameon=False, fontsize=8); ax.set_title("Hub failure vs random failure"); plt.tight_layout()
plt.savefig(f"{OUT}/fig3_failure_strategies.png"); plt.close()
r10 = rem.iloc[9]
say(f"\n## E4. Failure strategies\n- With k=10 failed packages: random {r10['random_%']:.1f}% vs top-impact-score {r10['top_impact_score_%']:.1f}% "
    f"vs greedy {r10['greedy_best_%']:.1f}% of the ecosystem affected.")

# ------------------- E5 agreement with other importance measures
pr = pd.Series(nx.pagerank(G))   # edge A->B = "A depends on B", so rank flows to dependencies
cmp_ = {"in-degree (direct dependents)": df.direct, "transitive dependents": df.transitive, "PageRank (dependency graph)": pr.reindex(df.index)}
if "weekly_downloads" in df: cmp_["weekly downloads"] = df.weekly_downloads
rows = []
for k, v in cmp_.items():
    m = v.notna(); rho, p = spearmanr(df.score[m], v[m]); rows.append((k, round(rho, 3), f"{p:.1e}"))
pd.DataFrame(rows, columns=["compared with", "Spearman rho", "p-value"]).to_csv(f"{OUT}/table4_correlation.csv", index=False)
say("\n## E5. Spearman correlation of impact score with other measures")
for r in rows: say(f"- {r[0]}: rho={r[1]} (p={r[2]})")
top10 = lambda s: set(s.sort_values(ascending=False).head(10).index)
say(f"- Top-10 overlap with PageRank: {len(top10(df.score) & top10(pr))}/10; with in-degree: {len(top10(df.score) & top10(df.direct))}/10")
fig, ax = plt.subplots(figsize=(5.2, 3.8)); ax.scatter(df.direct + 1, df.transitive + 1, s=6, alpha=.4)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Direct dependents + 1"); ax.set_ylabel("Transitive dependents + 1")
ax.set_title("Direct vs transitive reach"); plt.tight_layout(); plt.savefig(f"{OUT}/fig4_direct_vs_transitive.png"); plt.close()
hidden = df[(df.direct <= df.direct.quantile(.9)) & (df.transitive >= df.transitive.quantile(.99))].sort_values("transitive", ascending=False)
hidden[cols].round(2).head(10).to_csv(f"{OUT}/table5_hidden_hubs.csv")
say(f"- 'Hidden hubs' (few direct dependents but top-1% transitive reach): {len(hidden)} packages, e.g. {', '.join(hidden.index[:5])}")

# ------------------------------------------ E6 weight sensitivity
W = {"default (.5,.3,.2)": (.5, .3, .2), "equal": (1/3, 1/3, 1/3), "reach-heavy (.8,.1,.1)": (.8, .1, .1),
     "depth-heavy (.2,.6,.2)": (.2, .6, .2), "direct-heavy (.2,.2,.6)": (.2, .2, .6)}
base = df.score; rows = []
act = df.transitive > 0            # ignore the many packages nobody depends on (all tied at ~0)
for k, (a, b, c) in W.items():
    s_ = 100 * (a * df.t_reach + b * df.t_depth + c * df.t_direct)
    rows.append((k, round(spearmanr(base[act], s_[act])[0], 3), len(top10(base) & top10(s_))))
pd.DataFrame(rows, columns=["weights (reach, depth, direct)", "Spearman vs default (packages with ≥1 dependent)", "Top-10 overlap"]).to_csv(f"{OUT}/table6_weight_sensitivity.csv", index=False)
say("\n## E6. Weight sensitivity"); [say(f"- {r[0]}: rho={r[1]}, top-10 overlap={r[2]}/10") for r in rows]

# ------------------------------------------ E7 runtime scaling
rows = []
for n in [1000, 2000, 5000, 10000, 20000, 50000]:
    g = synthetic_dag(n, m=3, seed=n); hub = max(g.in_degree(), key=lambda x: x[1])[0]
    t = time.perf_counter(); br = blast_radius(g, hub); impact_score(g, hub, br=br); t1 = (time.perf_counter() - t) * 1000
    rows.append((n, g.number_of_edges(), br["n_affected"], round(t1, 1)))
rt = pd.DataFrame(rows, columns=["nodes", "edges", "affected_by_top_hub", "single_query_ms"]); rt.to_csv(f"{OUT}/table7_runtime.csv", index=False)
fig, ax = plt.subplots(figsize=(5.2, 3.6)); ax.plot(rt.nodes, rt.single_query_ms, "o-"); ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Graph size (packages)"); ax.set_ylabel("Single query time (ms)"); ax.set_title("Query time vs graph size")
plt.tight_layout(); plt.savefig(f"{OUT}/fig5_runtime.png"); plt.close()
say("\n## E7. Runtime (synthetic graphs, worst case = most-depended-on package)"); say(rt.to_markdown(index=False))

# ------------------------------------------ case-study chain + example for paper
ex = top.index[0]; br = blast_radius(G, ex)
far = max(br["paths"].values(), key=len)
say(f"\n## Example blast-radius query: `{ex}`\n- affected: {br['n_affected']} (direct {br['n_direct']}), max depth {br['max_depth']}, score {impact_score(G, ex):.2f}")
say("- longest shortest-path example: " + " -> ".join(far))
open(f"{OUT}/summary.md", "w").write("\n".join(S) + "\n")
print("\nDone. See the results/ folder.")
