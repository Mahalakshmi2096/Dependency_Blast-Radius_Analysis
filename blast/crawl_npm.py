"""Crawl a sample of the real npm dependency graph (runtime dependencies only)."""
import json, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

SEEDS = ["express","react","lodash","webpack","typescript","eslint","jest","axios","next","vue",
         "mongoose","babel-core","@babel/core","moment","request","chalk","commander","yargs","mocha",
         "jquery","rxjs","socket.io","gulp","grunt","nodemon","prettier","rollup","vite","tailwindcss",
         "sequelize","passport","body-parser","cors","dotenv","uuid","debug","bluebird","underscore",
         "async","glob","rimraf","mkdirp","minimist","semver","inquirer","winston","redis","pg","mysql"]

def _get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "blast-radius-study"}), timeout=20) as r:
                return json.load(r)
        except Exception:
            time.sleep(0.5 * (i + 1))
    return None

def deps_of(pkg):
    d = _get("https://registry.npmjs.org/" + urllib.parse.quote(pkg, safe="@") .replace("@", "%40").replace("/", "%2f") + "/latest")
    return pkg, (list(d.get("dependencies", {})) if d else None)

def downloads_of(pkg):
    d = _get("https://api.npmjs.org/downloads/point/last-week/" + urllib.parse.quote(pkg, safe="@/"))
    return pkg, (d.get("downloads") if d else None)

def popular_seeds(n_per_query=250):
    """Extra seeds: most popular packages for a few keyword searches (registry search API)."""
    out = []
    for kw in ["framework","cli","react","testing","build","database","http","logging","parser","utility","typescript","plugin"]:
        d = _get(f"https://registry.npmjs.org/-/v1/search?text=keywords:{kw}&size={n_per_query}&popularity=1.0&quality=0.0&maintenance=0.0")
        out += [o["package"]["name"] for o in (d or {}).get("objects", [])]
    return out

def crawl(max_nodes=4000, workers=24):
    seeds = list(dict.fromkeys(SEEDS + popular_seeds()))
    print(f"  {len(seeds)} seed packages", file=sys.stderr)
    seen, edges, frontier = set(seeds), [], list(seeds)
    with ThreadPoolExecutor(workers) as ex:
        while frontier and len(seen) < max_nodes:
            nxt = []
            for pkg, deps in ex.map(deps_of, frontier):
                for d in deps or []:
                    edges.append((pkg, d))
                    if d not in seen and len(seen) < max_nodes:
                        seen.add(d); nxt.append(d)
            print(f"  crawled {len(seen)} packages, {len(edges)} edges", file=sys.stderr)
            frontier = nxt
        done = {a for a, _ in edges}
        todo = [p for p in frontier if p not in done]       # packages added but never expanded
        for pkg, deps in ex.map(deps_of, todo):
            edges += [(pkg, d) for d in deps or []]
        # make sure edges only point inside the sample
        edges = [(a, b) for a, b in edges if b in seen]
    return sorted(seen), edges

if __name__ == "__main__":
    nodes, edges = crawl(int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 4000)
    with open("data/npm_edges.csv", "w") as f:
        f.write("package,depends_on\n")
        for a, b in edges: f.write(f"{a},{b}\n")
    if "--downloads" not in sys.argv:
        print(len(nodes), "nodes", len(edges), "edges (run with --downloads to also fetch weekly downloads)"); sys.exit()
    print("fetching weekly downloads ...", file=sys.stderr)
    with ThreadPoolExecutor(24) as ex:
        dl = dict(ex.map(downloads_of, nodes))
    with open("data/npm_downloads.csv", "w") as f:
        f.write("package,weekly_downloads\n")
        for p, v in dl.items():
            if v is not None: f.write(f"{p},{v}\n")
    print(len(nodes), "nodes", len(edges), "edges;", sum(v is not None for v in dl.values()), "download counts")
