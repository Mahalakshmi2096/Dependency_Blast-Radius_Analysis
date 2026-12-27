## E1. Dataset statistics (real npm sample)
- Packages (nodes): 3331
- Dependency links (edges): 9516
- Avg. dependencies per package: 2.86
- Max direct dependents: 136
- Max dependencies of one package: 177
- Packages with no dependents: 951
- Packages with no dependencies: 1097
- Longest dependency chain: 17
- Is acyclic (DAG): False
- Largest cycle group (SCC size): 5
- Median transitive dependents: 1.0
- Max transitive dependents: 377

## E2. Top-15 packages by estimated impact score
| package      |   direct |   transitive |   max_depth |   score |   reach_% |
|:-------------|---------:|-------------:|------------:|--------:|----------:|
| debug        |      136 |          332 |           5 |   56.76 |      10   |
| ms           |       14 |          377 |           6 |   53.85 |      11.3 |
| minimatch    |       54 |          203 |           5 |   51.49 |       6.1 |
| chalk        |      129 |          182 |           4 |   51.17 |       5.5 |
| semver       |      132 |          200 |           3 |   50.04 |       6   |
| tslib        |       98 |          156 |           4 |   49.56 |       4.7 |
| picomatch    |       40 |          211 |           4 |   49.24 |       6.3 |
| lodash       |      102 |          151 |           3 |   47.69 |       4.5 |
| strip-ansi   |       18 |          165 |           5 |   47.6  |       5   |
| mime-types   |       27 |          140 |           5 |   47.55 |       4.2 |
| string-width |       28 |          153 |           4 |   46.41 |       4.6 |
| entities     |       12 |          118 |           6 |   46.37 |       3.5 |
| commander    |       84 |          129 |           3 |   46.25 |       3.9 |
| mime-db      |        6 |          148 |           6 |   46.23 |       4.4 |
| zod          |       86 |          127 |           3 |   46.22 |       3.8 |

## E3. Distribution
- 28.5% of packages have no dependents; only 17.8% affect 10 or more packages (heavy-tailed).

## E4. Failure strategies
- With k=10 failed packages: random 2.5% vs top-impact-score 27.9% vs greedy 33.6% of the ecosystem affected.

## E5. Spearman correlation of impact score with other measures
- in-degree (direct dependents): rho=0.922 (p=0.0e+00)
- transitive dependents: rho=0.999 (p=0.0e+00)
- PageRank (dependency graph): rho=0.905 (p=0.0e+00)
- Top-10 overlap with PageRank: 6/10; with in-degree: 5/10
- 'Hidden hubs' (few direct dependents but top-1% transitive reach): 5 packages, e.g. ansi-regex, mime-db, is-unicode-supported, escalade, statuses

## E6. Weight sensitivity
- default (.5,.3,.2): rho=1.0, top-10 overlap=10/10
- equal: rho=0.999, top-10 overlap=8/10
- reach-heavy (.8,.1,.1): rho=0.999, top-10 overlap=9/10
- depth-heavy (.2,.6,.2): rho=0.993, top-10 overlap=5/10
- direct-heavy (.2,.2,.6): rho=0.974, top-10 overlap=6/10

## E7. Runtime (synthetic graphs, worst case = most-depended-on package)
|   nodes |   edges |   affected_by_top_hub |   single_query_ms |
|--------:|--------:|----------------------:|------------------:|
|    1000 |    2928 |                   999 |               9.2 |
|    2000 |    5885 |                  1999 |              15   |
|    5000 |   14799 |                  4995 |             155.5 |
|   10000 |   29688 |                  9999 |             119   |
|   20000 |   59694 |                 19999 |             342.2 |
|   50000 |  149593 |                 49825 |             712.5 |

## Example blast-radius query: `debug`
- affected: 332 (direct 136), max depth 5, score 56.76
- longest shortest-path example: @contract-case/contract-case-jest -> @contract-case/cli -> @contract-case/case-core -> @contract-case/case-core-plugin-http -> express -> debug
