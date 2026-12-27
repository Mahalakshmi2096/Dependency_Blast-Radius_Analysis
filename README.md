## Title of the Project
Dependency Blast-Radius Analysis: A Framework for Blast-Radius Quantification in Software Dependency Ecosystems

This project is a web-based tool that shows which software packages may be affected when one dependency has a problem. It models a software ecosystem as a dependency graph, traces the relationships in reverse, and calculates an estimated impact score for every package.

## About
Dependency Blast-Radius Analysis is a project designed to help developers understand how a problem in one software dependency can spread to other parts of a project or ecosystem.

Modern applications use many external libraries, and each library depends on further libraries. If a widely used package is compromised, removed, abandoned or found to contain a vulnerability, every package that directly or indirectly depends on it may be exposed. Existing vulnerability scanners report that a project uses a risky package, but they do not show how far the impact could spread.

This project represents packages as nodes and "depends on" relationships as directed edges in a graph built with NetworkX. When the user selects a package, the system traces the dependency relationships in reverse to find every package that may be affected, along with the connecting dependency paths. The result is shown as an interactive graph using Cytoscape.js, together with an estimated impact score.

The project was evaluated on a real sample of the npm ecosystem (3,331 packages and 9,516 dependency links) collected from the public npm registry. No machine learning model is used; the analysis is based entirely on graph algorithms.

The graph shows potential impact. It does not prove that every affected package is vulnerable, and the impact score is an estimated graph-based indicator, not a confirmed security-risk probability.

## Features
- Interactive dependency graph with packages as nodes and dependency relationships as arrows.
- Zoom, search and select individual packages.
- Blast-radius calculator that finds all direct and transitive dependents of a selected package.
- Percentile-based impact bands (Low, Moderate, High, Critical).
- Upload your own dependency data: package.json, package-lock.json, requirements.txt, CSV (package,depends_on) or JSON adjacency list.
- Built-in demo project and a real npm dataset.
- Experiment scripts that generate tables and figures for analysis (distributions, hub-failure simulation, weight sensitivity, runtime scaling).

## Requirements
### Hardware Requirements
* Processor: Intel i3 or above.
* RAM: Minimum 4 GB (8 GB recommended).
* Storage: Less than 100 MB for the project, dataset and results.
* Internet connection for installing packages and for collecting new data from the npm registry (optional).

### Software Requirements
* Operating System: Windows 10/11, Linux or macOS.
* Programming Language: Python 3.x.
* Development Environment: Visual Studio Code.
* Web Browser: Chrome, Edge or Firefox.
* Dataset: Dependency data collected from the public npm registry (included in data/npm_edges.csv).

### Libraries and Frameworks
* Flask – Web server and REST API.
* NetworkX – Dependency graph construction, reverse traversal and graph metrics.
* Cytoscape.js – Interactive graph visualization in the browser.
* HTML, CSS and JavaScript – User interface.
* Pandas and NumPy – Data processing and tables.
* SciPy – Statistical analysis (Spearman correlation).
* Matplotlib – Figures for the results.
* unittest – Unit tests for the core logic.

## System Architecture
The system follows these main steps:

1. Dataset Collection: Dependency data is collected from the public npm registry, or supplied by the user as a dependency file.
2. Graph Construction: Packages become nodes and "A depends on B" relationships become directed edges (A → B) in a NetworkX graph.
3. Reverse Traversal: For a selected package, a breadth-first search on the reversed graph finds every package that can reach it.
4. Blast-Radius Metrics: The number of direct dependents, transitive dependents, propagation depth and percentage of the ecosystem reached are calculated.
5. Impact Score: A weighted score combines reach, depth and direct dependents.
6. Path Extraction: The shortest dependency chain from every affected package to the selected package is recorded.
7. Visualization: The Flask API returns the results as JSON and Cytoscape.js displays the highlighted graph, score and list of affected packages.
8. Experimental Analysis: Scripts analyse the whole ecosystem and simulate failures to produce the results below.

<img width="2600" height="1144" alt="architecture" src="https://github.com/user-attachments/assets/b45ea100-3e32-4224-9157-203d979bf1c1" />

## Output

### Output 1 - Interactive Dependency Graph and Blast-Radius Calculator
The selected package is shown in red. Affected packages are coloured by dependency depth, unaffected packages are faded, and the blue arrows show the dependency paths to the selected package. Clicking an affected package shows its full dependency chain.

<img width="1907" height="868" alt="debug" src="https://github.com/user-attachments/assets/de1ff528-a5c4-44ff-b37b-e8e8b2eda78f" />

### Output 2 - Real npm Ecosystem Analysis
The tool was run on a sample of the npm ecosystem.

| Property | Value |
|---|---|
| Packages | 3,331 |
| Dependency links | 9,516 |
| Longest dependency chain | 17 |
| Packages with no dependents | 28.5% |
| Median transitive dependents | 1 |
| Maximum transitive dependents | 377 (`ms`, 11.3% of the sample) |
The distribution is heavy-tailed: most packages affect very few others, while a small number of packages affect hundreds.

<img width="1901" height="780" alt="npm" src="https://github.com/user-attachments/assets/246ad303-b085-4c40-a2fb-6e134f6e6ffc" />

### Output 3 - Highest-Impact Packages

| Package | Direct dependents | Transitive dependents | Max depth | Impact score |
|---|---|---|---|---|
| debug | 136 | 332 | 5 | 56.8 |
| ms | 14 | 377 | 6 | 53.9 |
| minimatch | 54 | 203 | 5 | 51.5 |
| chalk | 129 | 182 | 4 | 51.2 |
| semver | 132 | 200 | 3 | 50.0 |
| tslib | 98 | 156 | 4 | 49.6 |
| picomatch | 40 | 211 | 4 | 49.2 |
| lodash | 102 | 151 | 3 | 47.7 |
| strip-ansi | 18 | 165 | 5 | 47.6 |
| mime-types | 27 | 140 | 5 | 47.6 |

The full ranking is available in results/all_packages_scores.csv. The analysis also finds "hidden hubs" such as ansi-regex and mime-db: packages with few direct dependents but a large transitive reach.

### Output 4 - Score Validation and Sensitivity
The impact score was compared with other importance measures (Spearman correlation):

| Compared with | Correlation (ρ)|
|---|---|
| Direct dependents	| 0.922 |
| Transitive dependents | 0.999 |
| PageRank (dependency graph) | 0.905 |

### Output 5 - Performance
Query time for the most-depended-on package on synthetic scale-free graphs:

<img width="1144" height="792" alt="fig5_runtime" src="https://github.com/user-attachments/assets/46cfc847-8b9c-4934-9d07-be35c33cac1f" />

| Packages | Dependency links | Query time |
|---|---|---|
| 1,000 | 2,928 | 4.6 ms |
| 5,000 | 14,799 | 21.8 ms |
| 10,000 | 29,688 | 50.9 ms |
| 50,000 | 149,593 | 604.9 ms |

## Results and Impact
The project shows that the potential impact of a dependency problem can be measured and explored using graph algorithms alone. On the npm sample, a small number of packages (for example debug, ms, minimatch, chalk and semver) have a very large blast radius: failing the 10 highest-scoring packages affects about 28% of the sample, compared with about 2.5% for 10 random packages.

The interactive graph, affected-package list and dependency paths make the impact easy to understand in one place, and help developers decide which components to investigate first. The tool also accepts the user's own dependency files, so the same analysis can be applied to individual projects.

Future work: version-aware resolution, reachability analysis, combining vulnerability severity data (OSV, CVSS), replaying known incidents, and support for more ecosystems such as PyPI and Maven.

## Articles published / References
The project is based on research related to:
* Security risks and structure of software dependency networks.
* Vulnerability propagation in package ecosystems.
* Scale-free networks and the effect of hub failure.
* Graph analysis and visualization libraries.

[1] M. Zimmermann, C.-A. Staicu, and M. Pradel, "Small World with High Risks: A Study of Security Threats in the npm Ecosystem," in Proc. 28th USENIX Security Symposium, 2019.

[2] A. Decan, T. Mens, and E. Constantinou, "On the Impact of Security Vulnerabilities in the npm Package Dependency Network," in Proc. 15th Int. Conf. Mining Software Repositories (MSR), 2018.

[3] S. E. Ponta, H. Plate, and A. Sabetta, "Detection, assessment and mitigation of vulnerabilities in open source dependencies," Empirical Software Engineering, vol. 25, pp. 3175–3215, 2020.

[4] R. Albert, H. Jeong, and A.-L. Barabási, "Error and attack tolerance of complex networks," Nature, vol. 406, pp. 378–382, 2000.

[5] A. A. Hagberg, D. A. Schult, and P. J. Swart, "Exploring network structure, dynamics, and function using NetworkX," in Proc. 7th Python in Science Conference (SciPy), 2008.

[6] M. Franz, C. T. Lopes, G. Huck, Y. Dong, O. Sumer, and G. D. Bader, "Cytoscape.js: a graph theory library for visualisation and analysis," Bioinformatics, vol. 32, no. 2, pp. 309–311, 2016.
