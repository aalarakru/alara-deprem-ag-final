"""
Istanbul ISP Fiber Network Optimization
========================================
MIS Network Optimization Project

Problem Context:
    An ISP operating across 8 Istanbul districts needs to solve two problems:
    1. ROUTING : What is the lowest-latency path between any two districts?
    2. PLANNING: What is the cheapest set of cables to connect all districts?

Algorithms:
    - Dijkstra's Shortest Path      -> ROUTING   (minimize latency)
    - Kruskal's Minimum Span. Tree  -> PLANNING  (minimize cost)

Why NetworkX?
    NetworkX is the standard Python library for graph computations.
    It provides efficient, tested implementations of both algorithms.

Author : [Your Name]
Course : Management Information Systems
Date   : 2026
"""

import networkx as nx
import matplotlib
matplotlib.use('Agg')   # works without a screen / display
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import os
import sys


# =============================================================
# STEP 1 — LOAD DATA
# =============================================================
def load_network_data(filepath: str) -> pd.DataFrame:
    """
    Load fiber cable edge data from a CSV file.

    Why a separate CSV instead of hardcoding in Python?
        Separating data from code is a software engineering best practice.
        It lets us update the network topology without touching the algorithm.

    CSV Columns:
        source / target  : district names (graph endpoints)
        distance_km      : physical cable length in kilometers
        latency_ms       : signal delay in ms  -> used by Dijkstra
        cost_usd         : installation cost   -> used by Kruskal MST
        bandwidth_gbps   : maximum throughput in Gbps
        cable_type       : 'underground_fiber' or 'submarine_fiber'
    """
    if not os.path.exists(filepath):
        print(f"[ERROR] File not found: {filepath}")
        print("  Run from project root: python src/solution.py")
        sys.exit(1)

    df = pd.read_csv(filepath)
    print(f"[INFO] Loaded {len(df)} edges from '{filepath}'")
    return df


# =============================================================
# STEP 2 — BUILD GRAPH
# =============================================================
def build_graph(df: pd.DataFrame) -> nx.Graph:
    """
    Build an undirected weighted graph G = (V, E).

    Why undirected?
        Fiber cables carry data both ways, so every link is bidirectional.

    Why weighted?
        Not all links are equal — a 2 km cable has lower latency than 10 km.
        Weights let Dijkstra and Kruskal pick optimal routes.

    Default weight = latency_ms (used by Dijkstra shortest path).
    """
    G = nx.Graph()

    for _, row in df.iterrows():
        G.add_edge(
            row["source"], row["target"],
            latency_ms    = int(row["latency_ms"]),
            distance_km   = float(row["distance_km"]),
            cost_usd      = int(row["cost_usd"]),
            bandwidth_gbps= float(row["bandwidth_gbps"]),
            cable_type    = row["cable_type"],
            weight        = int(row["latency_ms"])  # default for Dijkstra
        )

    print(f"[INFO] Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    return G


# =============================================================
# STEP 3 — NETWORK STATISTICS
# =============================================================
def analyze_network(G: nx.Graph) -> dict:
    """
    Compute descriptive statistics about the network.

    is_connected -> True means every district can reach every other.
                   Required for a working ISP network.
    avg_degree   -> Average cable links per district.
                   Higher = more redundancy and fault tolerance.
    density      -> Ratio of actual links to maximum possible.
                   density=1.0 means fully connected (every pair linked).
    """
    return {
        "num_nodes"   : G.number_of_nodes(),
        "num_edges"   : G.number_of_edges(),
        "is_connected": nx.is_connected(G),
        "avg_degree"  : round(sum(dict(G.degree()).values()) / G.number_of_nodes(), 2),
        "density"     : round(nx.density(G), 4),
    }


# =============================================================
# STEP 4 — DIJKSTRA'S SHORTEST PATH
# =============================================================
def find_shortest_paths(G: nx.Graph, source: str):
    """
    Run Dijkstra's algorithm from source to all other nodes.

    Why Dijkstra?
        Guarantees minimum-weight path when all edge weights >= 0.
        Latency is always >= 0, so Dijkstra is the optimal algorithm here.
        Time complexity: O((V + E) log V) using a binary heap.

    Why latency_ms as weight (not distance_km)?
        ISPs route packets based on signal delay, not geographic distance.
        A longer cable with lower latency beats a shorter but slower one.

    Returns:
        lengths : {district_name -> minimum latency in ms}
        paths   : {district_name -> [node1, node2, ...full path...]}
    """
    lengths, paths = nx.single_source_dijkstra(G, source=source, weight="latency_ms")
    return lengths, paths


# =============================================================
# STEP 5 — MINIMUM SPANNING TREE (Kruskal)
# =============================================================
def compute_mst(G: nx.Graph):
    """
    Find the Minimum Spanning Tree using Kruskal's algorithm.

    What is an MST?
        A spanning tree connects all N nodes with exactly N-1 edges (no cycles).
        The MINIMUM spanning tree uses the cheapest N-1 edges possible.

    Business question answered:
        'What is the least expensive set of cables that still keeps
         every Istanbul district connected to the network?'

    Why Kruskal (not Prim)?
        NetworkX uses Kruskal by default for sparse graphs.
        Our graph has 13 edges / 8 nodes -> sparse -> Kruskal is efficient.

    Weight: cost_usd
        For infrastructure planning, installation cost (not latency)
        determines which links to include in a greenfield rollout.

    Returns: (mst_graph, total_cost, total_distance)
    """
    mst        = nx.minimum_spanning_tree(G, weight="cost_usd", algorithm="kruskal")
    total_cost = sum(d["cost_usd"]    for _, _, d in mst.edges(data=True))
    total_dist = sum(d["distance_km"] for _, _, d in mst.edges(data=True))

    print(f"\n[MST] Edges in tree   : {mst.number_of_edges()}")
    print(f"[MST] Total cable cost: ${total_cost:,}")
    print(f"[MST] Total cable len : {total_dist:.1f} km")

    return mst, total_cost, total_dist


# =============================================================
# STEP 6 — VISUALIZATION
# =============================================================

# Geographic positions of Istanbul districts (normalized 0-1).
# European side = left (lower x), Asian side = right (higher x).
# North = top (higher y), South = bottom (lower y).
POSITIONS = {
    "Sisli"   : (0.42, 0.82),
    "Beyoglu" : (0.30, 0.68),
    "Besiktas": (0.58, 0.75),
    "Fatih"   : (0.16, 0.52),
    "Kadikoy" : (0.68, 0.52),
    "Uskudar" : (0.76, 0.68),
    "Bakirkoy": (0.10, 0.25),
    "Maltepe" : (0.82, 0.20),
}

LABELS = {
    "Sisli":"Şişli","Beyoglu":"Beyoğlu","Besiktas":"Beşiktaş",
    "Fatih":"Fatih","Kadikoy":"Kadıköy","Uskudar":"Üsküdar",
    "Bakirkoy":"Bakırköy","Maltepe":"Maltepe"
}


def visualize_network(G, sp_nodes, sp_edges, mst, total_cost,
                      save_path="results/network_visualization.png"):
    """
    Two-panel network visualization.

    Left  panel: Dijkstra shortest path (Şişli -> Maltepe) in orange
    Right panel: Minimum Spanning Tree edges in green

    Design choices:
    - Dark background (#0d1117) matches GitHub's dark theme
    - Dashed lines for submarine cables (cross-Bosphorus)
    - Vertical dashed line marks the Bosphorus strait
    - Geographic positions approximate real Istanbul district locations,
      making the diagram intuitive for managers unfamiliar with graph theory
    """
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    fig.patch.set_facecolor("#0d1117")
    fig.suptitle("Istanbul ISP Fiber Network Optimization",
                 color="white", fontsize=14, fontweight="bold", y=0.98)

    mst_edge_set = set(tuple(sorted(e)) for e in mst.edges())

    panels = [
        ("Dijkstra — Shortest Path\nŞişli → Maltepe",          sp_edges,    "#ff6b35"),
        (f"Kruskal — Min. Spanning Tree\nTotal: ${total_cost:,}", mst_edge_set, "#3fb950"),
    ]

    for ax, (title, hi_edges, hi_color) in zip(axes, panels):
        ax.set_facecolor("#0d1117")
        ax.set_title(title, color="white", fontsize=11, fontweight="bold", pad=12)

        # Bosphorus strait divider
        ax.axvline(x=0.63, color="#1f2937", lw=1.5, ls="--", alpha=0.6, zorder=1)
        ax.text(0.63, 0.02, "— Boğaz —", color="#374151",
                fontsize=7, ha="center", fontstyle="italic")

        # Draw edges
        for u, v, d in G.edges(data=True):
            a, b  = POSITIONS[u], POSITIONS[v]
            ek    = tuple(sorted([u, v]))
            is_hi = ek in hi_edges
            ls    = (0, (5, 3)) if d["cable_type"] == "submarine_fiber" else "solid"

            ax.plot([a[0], b[0]], [a[1], b[1]],
                    color=hi_color if is_hi else "#2d333b",
                    linewidth=3.5 if is_hi else 1.5,
                    linestyle=ls, zorder=2, solid_capstyle="round")

            # Edge label
            mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
            lbl = f"{d['latency_ms']}ms" if hi_color == "#ff6b35" else f"${d['cost_usd']//1000}k"
            ax.text(mx, my + 0.03, lbl, fontsize=6.5, ha="center",
                    color=hi_color if is_hi else "#555e6c",
                    fontfamily="monospace",
                    fontweight="bold" if is_hi else "normal")

        # Draw nodes
        for nid, (nx2, ny2) in POSITIONS.items():
            is_on_path = (nid in sp_nodes) and (hi_color == "#ff6b35")
            color = hi_color if is_on_path else "#238636"

            ax.scatter(nx2, ny2, s=200 if nid in ("Sisli","Maltepe") else 130,
                       c=color, zorder=5, edgecolors="#0d1117", linewidths=2.5)

            if nid in ("Sisli", "Maltepe"):
                ax.scatter(nx2, ny2, s=420, c="none",
                           edgecolors=hi_color, linewidths=1, alpha=0.3, zorder=4)

            ax.text(nx2, ny2 - 0.08, LABELS[nid], fontsize=8.5,
                    color="white", ha="center", va="top", fontweight="bold")

        ax.set_xlim(-0.05, 1.05)
        ax.set_ylim(-0.05, 1.05)
        ax.axis("off")

    legend_items = [
        mpatches.Patch(color="#ff6b35", label="Dijkstra shortest path"),
        mpatches.Patch(color="#3fb950", label="MST minimum cost"),
        mpatches.Patch(color="#238636", label="District node"),
        mpatches.Patch(color="#2d333b", label="Fiber cable link"),
    ]
    fig.legend(handles=legend_items, loc="lower center", ncol=4,
               facecolor="#161b22", edgecolor="#30363d",
               labelcolor="white", fontsize=9, framealpha=0.95,
               bbox_to_anchor=(0.5, 0.01))

    plt.tight_layout(rect=[0, 0.07, 1, 0.97])
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=150, bbox_inches="tight", facecolor="#0d1117")
    plt.close()
    print(f"[INFO] Visualization saved -> {save_path}")


# =============================================================
# STEP 7 — SAVE RESULTS TO FILE
# =============================================================
def save_results(stats, lengths, paths, source, total_cost, total_dist,
                 save_path="results/solution_output.txt"):
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("  Istanbul ISP Fiber Network — Results\n")
        f.write("=" * 60 + "\n\n")

        f.write("-- NETWORK STATISTICS --\n")
        for k, v in stats.items():
            f.write(f"  {k:<25}: {v}\n")

        f.write(f"\n-- DIJKSTRA FROM '{source}' (weight: latency_ms) --\n")
        for t, d in sorted(lengths.items(), key=lambda x: x[1]):
            if t != source:
                f.write(f"  {t:<12}: {d:>4} ms  |  {' -> '.join(paths[t])}\n")

        f.write(f"\n-- MINIMUM SPANNING TREE (weight: cost_usd) --\n")
        f.write(f"  Total cost  : ${total_cost:,}\n")
        f.write(f"  Total length: {total_dist:.1f} km\n")

        f.write("\n-- MANAGERIAL INTERPRETATION --\n")
        f.write(
            "  The Sisli -> Besiktas corridor is the most critical link,\n"
            "  carrying traffic to both the European and Asian sides.\n"
            "  Priority: bandwidth upgrade + redundant backup cable.\n\n"
            f"  MST shows 7 links suffice for full connectivity at ${total_cost:,}.\n"
            "  The remaining 6 links provide redundancy for production use.\n"
        )
    print(f"[INFO] Results saved -> {save_path}")


# =============================================================
# MAIN — RUN ALL STEPS IN ORDER
# =============================================================
def main():
    print("\n" + "=" * 60)
    print("  Istanbul ISP Fiber Network Optimization")
    print("=" * 60)

    # Step 1 & 2: Load data and build graph
    df = load_network_data("data/network_data.csv")
    G  = build_graph(df)

    # Step 3: Analyze
    stats = analyze_network(G)
    print("\n-- Network Statistics --")
    for k, v in stats.items():
        print(f"  {k:<25}: {v}")

    # Step 4: Dijkstra
    source = "Sisli"
    lengths, paths = find_shortest_paths(G, source)
    print(f"\n-- Dijkstra Paths from '{source}' --")
    for t, d in sorted(lengths.items(), key=lambda x: x[1]):
        if t != source:
            print(f"  {t:<12}: {d:>4} ms  |  {' -> '.join(paths[t])}")

    # Build edge set for visualization
    sp_target = "Maltepe"
    sp_nodes  = paths[sp_target]
    sp_edges  = set(tuple(sorted([sp_nodes[i], sp_nodes[i+1]]))
                    for i in range(len(sp_nodes)-1))

    # Step 5: MST
    mst, total_cost, total_dist = compute_mst(G)

    # Step 6: Visualize
    visualize_network(G, sp_nodes, sp_edges, mst, total_cost)

    # Step 7: Save results
    save_results(stats, lengths, paths, source, total_cost, total_dist)

    print("\n[DONE] Check the results/ folder for outputs.\n")


if __name__ == "__main__":
    main()
