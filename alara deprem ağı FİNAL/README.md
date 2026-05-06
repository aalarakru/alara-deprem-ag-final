# Istanbul ISP Fiber Network Optimization

> **MIS Network Optimization Project** — Shortest Path & Minimum Spanning Tree Analysis  
> Using NetworkX and Python to optimize an Internet Service Provider's fiber optic network across Istanbul districts.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![NetworkX](https://img.shields.io/badge/NetworkX-3.x-brightgreen)
![License](https://img.shields.io/badge/License-MIT-blue)

---

## 1. Real-World Problem Context

Istanbul is one of the most densely populated cities in the world, spanning both the European and Asian continents. A major Internet Service Provider (ISP) operating in Istanbul must lay fiber optic cables across 8 key districts to deliver broadband service to residential and corporate customers.

The ISP faces two interconnected infrastructure decisions:
1. **Routing** — For any data packet originating in one district, what is the lowest-latency path to reach another district?
2. **Planning** — When expanding the network to a new area, what is the minimum-cost set of cable connections that still keeps all districts connected?

This project applies **Dijkstra's Shortest Path** algorithm to solve the routing problem and **Kruskal's Minimum Spanning Tree** algorithm to solve the planning problem, using a hypothetical but realistic fiber network dataset based on actual Istanbul geography.

---

## 2. Problem Definition

| Property | Value |
|----------|-------|
| **Network type** | Undirected weighted graph |
| **Optimization goal 1** | Minimize end-to-end latency (ms) between districts |
| **Optimization goal 2** | Minimize total cable cost (USD) while maintaining full connectivity |
| **Algorithm 1** | Dijkstra's Shortest Path |
| **Algorithm 2** | Kruskal's Minimum Spanning Tree |
| **MIS context** | ISP infrastructure planning & traffic routing |

**Why latency instead of distance?**  
In telecommunications, data packets are routed based on signal propagation delay (latency in milliseconds), not physical distance. A longer cable with lower latency (e.g., a newer underground fiber) is preferable to a shorter but older cable with higher latency.

---

## 3. Network Model

The network is modeled as an **undirected weighted graph G = (V, E)** where:

- **V (Vertices/Nodes)** = Istanbul districts that serve as fiber network hubs
- **E (Edges)** = Fiber optic cable connections between districts
- **Weight** = `latency_ms` for shortest-path routing; `cost_usd` for MST planning

```
         Şişli ────── Beşiktaş ─────── Üsküdar
          │  \           │     \           │
          │   Beyoğlu   │      Kadıköy    │
          │      │       │         │       │
         Fatih ──┘       └─── (submarine) │
          │                              │
       Bakırköy ─────────────────── Maltepe
```

---

## 4. Nodes and Edges

### Nodes (8 Istanbul Districts)

| Node ID | District | Side | Role |
|---------|----------|------|------|
| Sisli | Şişli | European | Main Hub |
| Beyoglu | Beyoğlu | European | Transit Node |
| Besiktas | Beşiktaş | European | Transit Node |
| Fatih | Fatih | European | Transit Node |
| Kadikoy | Kadıköy | Asian | Transit Node |
| Uskudar | Üsküdar | Asian | Transit Node |
| Bakirkoy | Bakırköy | European | Edge Node |
| Maltepe | Maltepe | Asian | Edge Node |

### Edges (13 Fiber Cable Links)

Stored in [`data/network_data.csv`](data/network_data.csv)

| Column | Unit | Description |
|--------|------|-------------|
| `source` | — | Origin district |
| `target` | — | Destination district |
| `distance_km` | kilometers | Physical cable length |
| `latency_ms` | milliseconds | Signal propagation delay |
| `cost_usd` | USD | Installation cost |
| `bandwidth_gbps` | Gbps | Maximum link capacity |
| `cable_type` | — | `underground_fiber` or `submarine_fiber` |

**Assumptions:**
- Latency is proportional to distance but adjusted for cable type (submarine cables have ~15% higher latency per km due to signal amplification overhead).
- Costs are hypothetical estimates based on typical Turkish ISP infrastructure pricing (2024).
- All links are bidirectional (undirected graph).

---

## 5. Selected Algorithm

### Primary: Dijkstra's Shortest Path
- **Input weight:** `latency_ms`
- **Finds:** The minimum-latency path from a source district to all other districts
- **Time complexity:** O((V + E) log V) with a binary heap
- **Why Dijkstra?** All edge weights are non-negative (latency ≥ 0), making Dijkstra optimal. Bellman-Ford would be unnecessary overhead.

### Secondary: Kruskal's Minimum Spanning Tree
- **Input weight:** `cost_usd`
- **Finds:** The cheapest subset of cables that keeps all 8 districts connected
- **Time complexity:** O(E log E)
- **Why MST?** The ISP needs to minimize capital expenditure when deciding which links to include in a greenfield network rollout.

---

## 6. Python Implementation

### Dependencies

```bash
pip install -r requirements.txt
```

### Key Code Sections

**Graph construction** (`src/solution.py`):  
The graph is built using NetworkX's `Graph()` class. Each row in the CSV becomes a weighted edge with `latency_ms` as the default weight for Dijkstra.

**Dijkstra execution** (`src/solution.py`):
```python
lengths, paths = nx.single_source_dijkstra(G, source="Sisli", weight="latency_ms")
```
`nx.single_source_dijkstra` returns both the minimum distances and the actual paths, allowing us to reconstruct the full route.

**MST execution** (`src/solution.py`):
```python
mst = nx.minimum_spanning_tree(G, weight="cost_usd", algorithm="kruskal")
```
NetworkX uses Kruskal's algorithm for sparse graphs — efficient for our 8-node, 13-edge network.

**Visualization** (`src/solution.py`):  
Matplotlib draws the network using approximate geographic coordinates for each district. Shortest paths are highlighted in orange; MST edges in green.

---

## 7. Results

### Shortest Paths from Şişli (Main Hub)

| Destination | Latency | Path |
|------------|---------|------|
| Beyoğlu | 5 ms | Şişli → Beyoğlu |
| Beşiktaş | 8 ms | Şişli → Beşiktaş |
| Fatih | 10 ms | Şişli → Fatih |
| Üsküdar | 22 ms | Şişli → Beşiktaş → Üsküdar |
| Bakırköy | 25 ms | Şişli → Fatih → Bakırköy |
| Kadıköy | 26 ms | Şişli → Beşiktaş → Kadıköy |
| Maltepe | 38 ms | Şişli → Beşiktaş → Üsküdar → Maltepe |

### MST Results
- **Total MST cost:** $185,500
- **Total MST cable length:** 31.7 km
- **MST edges:** 7 links (6 redundant connections eliminated)

![Network Visualization](results/network_visualization.png)

---

## 8. Managerial Interpretation

**For ISP Network Engineers:**  
The Dijkstra analysis confirms that the Şişli → Beşiktaş corridor is the most critical path in the network, carrying traffic to both the European and Asian sides. This corridor should be the first candidate for:
- Bandwidth upgrades (upgrading from 10 Gbps to 100 Gbps)
- Physical redundancy (laying a parallel backup cable)

**For ISP Finance & Planning Teams:**  
The MST result shows that only 7 fiber links are necessary to maintain full connectivity across all 8 districts at a minimum cost of **$185,500**. The 6 additional links in the full network provide redundancy and load balancing — a justified investment for a production ISP, but optional during initial rollout.

**Cross-Bosphorus Links:**  
The submarine cables connecting the European and Asian sides (Beşiktaş–Kadıköy, Fatih–Üsküdar) are the most expensive links per kilometer. The MST analysis suggests that only one of these crossings is strictly necessary — a key insight for budget-constrained expansion scenarios.

---

## 9. How to Run the Code

### Prerequisites
- Python 3.10 or higher
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/your-username/mis-network-optimization-project.git
cd mis-network-optimization-project

# Install dependencies
pip install -r requirements.txt

# Run the solution
python src/solution.py
```

### Expected Output
```
============================================================
  Istanbul ISP Fiber Network Optimization
============================================================
[INFO] Loaded 13 edges from 'data/network_data.csv'
[INFO] Graph: 8 nodes, 13 edges

-- Network Statistics --
  num_nodes                : 8
  num_edges                : 13
  is_connected             : True
  avg_degree               : 3.25
  density                  : 0.4643

-- Dijkstra Paths from 'Sisli' --
  Beyoglu     :    5 ms  |  Sisli -> Beyoglu
  Besiktas    :    8 ms  |  Sisli -> Besiktas
  Fatih       :   10 ms  |  Sisli -> Fatih
  Uskudar     :   22 ms  |  Sisli -> Besiktas -> Uskudar
  Bakirkoy    :   25 ms  |  Sisli -> Fatih -> Bakirkoy
  Kadikoy     :   26 ms  |  Sisli -> Besiktas -> Kadikoy
  Maltepe     :   38 ms  |  Sisli -> Besiktas -> Uskudar -> Maltepe

[MST] Edges in tree   : 7
[MST] Total cable cost: $185,500
[MST] Total cable len : 31.7 km
[INFO] Visualization saved -> results/network_visualization.png
[INFO] Results saved -> results/solution_output.txt

[DONE] Check the results/ folder for outputs.
```

---

## 10. References

- Cormen, T. H., et al. (2022). *Introduction to Algorithms* (4th ed.). MIT Press.
- NetworkX Developers. (2024). *NetworkX Documentation*. https://networkx.org/documentation/stable/
- Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik*, 1(1), 269–271.
- Kruskal, J. B. (1956). On the shortest spanning subtree of a graph. *Proceedings of the American Mathematical Society*, 7(1), 48–50.
- Istanbul Metropolitan Municipality Open Data Portal. (2024). *District boundary and infrastructure data*. https://data.ibb.gov.tr
- Turk Telekom. (2024). *Fiber infrastructure reports*. https://www.turktelekom.com.tr

---

*This project uses hypothetical network data inspired by Istanbul's real geography and typical ISP infrastructure parameters. It is created for academic purposes as part of a Management Information Systems course.*
