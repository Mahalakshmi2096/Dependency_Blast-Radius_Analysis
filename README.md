# Dependency Blast-Radius Mapper

Estimates **what may be affected when one software dependency has a problem**, using only graph algorithms (no AI model).

Convention: an edge `A -> B` means "A depends on B". The *blast radius* of B = every package that can reach B (its transitive dependents).

## 1. Setup (5 minutes)
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m unittest tests.test_core                    # 5 tests should pass
```

## 2. Three ways to use it
| Goal | Command |
|---|---|
| Web tool (graph, blast radius, score) | `python app.py` then open http://127.0.0.1:5000 |
| All paper tables + figures | `python experiments.py`  → files appear in `results/` |
| Re-collect the real npm dataset | `python -m blast.crawl_npm 4000` (add `--downloads` to also fetch weekly downloads) |

Web tool: search a package → **Analyze blast radius** → affected packages are coloured by depth; click one to see its dependency path.
Upload your own `package.json`, `package-lock.json`, `requirements.txt`, CSV (`package,depends_on`) or JSON adjacency list `{"A":["B","C"]}`.

## 3. The impact score (explain this in the paper)
```
score = 100 × ( 0.5·reach + 0.3·depth + 0.2·direct )
reach  = log(1+A) / log(N)     A = transitive dependents,  N = packages in graph
depth  = D / Dmax              D = longest chain from the package to an affected one, Dmax = longest chain in the graph
direct = log(1+d) / log(N)     d = direct dependents
```
Log scale is used because reach is heavy-tailed. Weights (0.5/0.3/0.2) are a design choice; experiment E6 tests their sensitivity.
**It is an estimated graph-based score, not a confirmed security-risk probability.** Affected ≠ vulnerable.
Bands (Low/Moderate/High/Critical) are percentile-based: top 1% / 5% / 20% of packages in the loaded graph.

## 4. How the results map to your paper
| Paper section | Use | File |
|---|---|---|
| Dataset | Table 1 – npm sample statistics | `results/table1_dataset_stats.csv` |
| Dataset / Results | Fig 1 – heavy-tailed distributions (real vs synthetic) | `fig1_distributions.png` |
| Results | Table 2 – top-15 packages by score | `table2_top15_by_score.csv` |
| Results | Fig 2 – score distribution | `fig2_score_hist.png` |
| Results | Fig 3 + Table 3 – hub failure vs random failure | `fig3_failure_strategies.png`, `table3_failure_strategies.csv` |
| Validation | Table 4 – agreement with in-degree / PageRank | `table4_correlation.csv` |
| Discussion | Table 5 – "hidden hubs" (few direct dependents, big reach); Fig 4 | `table5_hidden_hubs.csv`, `fig4_direct_vs_transitive.png` |
| Ablation | Table 6 – weight sensitivity | `table6_weight_sensitivity.csv` |
| Performance | Table 7 + Fig 5 – query time vs graph size | `table7_runtime.csv`, `fig5_runtime.png` |
| Quick numbers for text | all key numbers as sentences | `results/summary.md` |

Suggested paper outline: Abstract → Introduction → Related work → Method (graph model, blast radius algorithm, score) → Implementation (Flask/NetworkX/Cytoscape.js, screenshot of the tool) → Experimental setup (dataset) → Results (E1–E7) → Discussion & limitations → Conclusion.

## 5. Limitations you should state in the paper
- Dataset = a **sample** of npm: ~2,800 popular seed packages (from registry search) plus their dependency closure, capped at 4,000 packages; **latest version, runtime `dependencies` only** (no dev/peer/optional); links to packages outside the sample are dropped. Blast radius is therefore *relative to this sample*, not the full ecosystem (≈ millions of packages). Record the collection date (22 Dec 2026).
- Declared dependencies are an **upper bound**: a link does not prove the code path is exercised (reachability analysis is future work).
- Version constraints are not resolved; each package is treated as one node.
- The score is heuristic; there is no ground-truth label for "true impact". Validation here is internal consistency (correlations, sensitivity) and failure simulation, not incident replay. A natural extension is replaying known incidents (e.g. left-pad, event-stream) on a graph snapshot from that time.
- Weekly download counts could not be fetched while building (the API was blocked in the build environment). On your computer run `python -m blast.crawl_npm 4000 --downloads` and re-run `experiments.py`: a download correlation row will appear automatically in Table 4 and a column in Table 2.
- Synthetic graphs (preferential-attachment DAG) are used for scaling tests only; their tail is heavier than the real sample (Fig 1).

## 6. Findings from the included run (check against your own run)
- 3,331 packages / 9,516 links; heavy-tailed: 28.5 % of packages have no dependents, median blast radius = 1, maximum = 377 (`ms`, 11 % of the sample).
- Top by score: `debug`, `ms`, `minimatch`, `chalk`, `semver`, `tslib`, `picomatch`, `lodash`.
- Failing the 10 highest-scoring packages affects ≈ 28 % of the sample vs ≈ 2.5 % for 10 random packages (greedy optimum ≈ 34 %).
- The score is strongly correlated with in-degree (ρ = 0.92) and PageRank (ρ = 0.91) and almost identical in ranking to transitive dependents (ρ = 0.999): be honest that its added value is *explainability and depth awareness* (e.g. it surfaces "hidden hubs" like `ansi-regex`, `mime-db`), not a radically different ranking.
- Ranking by score is not better than ranking by direct dependents at predicting hub-failure coverage (Fig 3), both are far above random.
## Title of the Project
Small description about the project like one below
The integration of a chatbot within a hostel booking system, aimed at streamlining the reservation process for students and improving the overall user experience.

## About
<!--Detailed Description about the project-->
Tailored Chatbot for Hostel Booking System is a project designed to integrate a chatbot that leverages advanced natural language processing techniques to understand and respond to user queries to the hostel booking system. Traditional hostel booking processes are often time-consuming and involve manual searches and extensive communication with hostel staff. This project seeks to overcome these challenges by creating an easy-to-use chatbot interface that assists students in addressing inquiries.

## Features
<!--List the features of the project as shown below-->
- Implements advance neural network method.
- A framework based application for deployment purpose.
- High scalability.
- Less time complexity.
- A specific scope of Chatbot response model, using json data format.

## Requirements
<!--List the requirements of the project as shown below-->
* Operating System: Requires a 64-bit OS (Windows 10 or Ubuntu) for compatibility with deep learning frameworks.
* Development Environment: Python 3.6 or later is necessary for coding the sign language detection system.
* Deep Learning Frameworks: TensorFlow for model training, MediaPipe for hand gesture recognition.
* Image Processing Libraries: OpenCV is essential for efficient image processing and real-time hand gesture recognition.
* Version Control: Implementation of Git for collaborative development and effective code management.
* IDE: Use of VSCode as the Integrated Development Environment for coding, debugging, and version control integration.
* Additional Dependencies: Includes scikit-learn, TensorFlow (versions 2.4.1), TensorFlow GPU, OpenCV, and Mediapipe for deep learning tasks.

## System Architecture
<!--Embed the system architecture diagram as shown below-->

![Screenshot 2023-11-25 133637](https://github.com/<<yourusername>>/Hand-Gesture-Recognition-System/assets/75235455/a60c11f3-0a11-47fb-ac89-755d5f45c995)


## Output

<!--Embed the Output picture at respective places as shown below as shown below-->
#### Output1 - Name of the output

![Screenshot 2023-11-25 134037](https://github.com/<<yourusername>>/Hand-Gesture-Recognition-System/assets/75235455/8c2b6b5c-5ed2-4ec4-b18e-5b6625402c16)

#### Output2 - Name of the output
![Screenshot 2023-11-25 134253](https://github.com/<<yourusername>>/Hand-Gesture-Recognition-System/assets/75235455/5e05c981-05ca-4aaa-aea2-d918dcf25cb7)

Detection Accuracy: 96.7%
Note: These metrics can be customized based on your actual performance evaluations.


## Results and Impact
<!--Give the results and impact as shown below-->
The Sign Language Detection System enhances accessibility for individuals with hearing and speech impairments, providing a valuable tool for inclusive communication. The project's integration of computer vision and deep learning showcases its potential for intuitive and interactive human-computer interaction.

This project serves as a foundation for future developments in assistive technologies and contributes to creating a more inclusive and accessible digital environment.

## Articles published / References
1. N. S. Gupta, S. K. Rout, S. Barik, R. R. Kalangi, and B. Swampa, “Enhancing Heart Disease Prediction Accuracy Through Hybrid Machine Learning Methods ”, EAI Endorsed Trans IoT, vol. 10, Mar. 2024.
2. A. A. BIN ZAINUDDIN, “Enhancing IoT Security: A Synergy of Machine Learning, Artificial Intelligence, and Blockchain”, Data Science Insights, vol. 2, no. 1, Feb. 2024.




