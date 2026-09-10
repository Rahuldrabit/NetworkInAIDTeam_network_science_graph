"""Reproducible analysis + figure generation for the NSysS 2026 submission.

Reads the two edge/node CSV files in the repository, builds directed and
undirected views of each coordination network, computes every number that
appears in the paper, and writes vector figures into figures/.

Usage:  python analysis.py
"""
import os, random, json
import numpy as np
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from networkx.algorithms.community import louvain_communities, modularity

SEED = 7
random.seed(SEED); np.random.seed(SEED)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 8,
    "axes.labelsize": 8, "axes.titlesize": 8.5, "legend.fontsize": 7,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "pdf.fonttype": 42,
})
BLUE, ORANGE, GREEN, GREY = "#2b6cb0", "#dd6b20", "#2f855a", "#718096"

DATASETS = {
    "Emergency": (os.path.join(ROOT, "EmegencyTeam", "edge.csv"),
                  os.path.join(ROOT, "EmegencyTeam", "node.csv")),
    "Rehabilitation": (os.path.join(ROOT, "RehabilitationTeam", "edge.csv"),
                       os.path.join(ROOT, "RehabilitationTeam", "node.csv")),
}
SHORT = {
    "Fund Collection Team": "FundColl", "Fund Distribution Team": "FundDist",
    "Goods Purchase Team": "GoodsPur", "Goods Transportation Team (Purchase)": "TransPur",
    "Goods Transportation Team (Distribution)": "TransDist",
    "Volunteer Collection Team": "VolColl", "Volunteer Management Team": "VolMgmt",
    "Work Distribution Team": "WorkDist", "Audit Team": "Audit", "Zila Team": "Zila",
    "Upazila Team": "Upazila", "Local Representative Team": "LocalRep",
    "Social Media Team": "SocMedia", "Planning Team": "Planning",
    "Information Collection Team": "InfoColl", "Information Validation Team": "InfoVal",
    "Rehabilitation Team": "Rehab", "Goods Distribution Planning Team": "DistPlan",
}


def load(edge_csv, node_csv):
    e = pd.read_csv(edge_csv)
    n = pd.read_csv(node_csv)
    e = e[e["Source"] != e["Target"]].drop_duplicates()          # drop self-loops/dupes
    labels = dict(zip(n["id"].astype(int), n["label"]))
    D = nx.DiGraph(); D.add_nodes_from(labels)
    D.add_edges_from((int(r.Source), int(r.Target)) for r in e.itertuples())
    nx.set_node_attributes(D, labels, "label")
    return D, labels


def null_models(U, n_rand=1000):
    """C and L for three references, all matched on N and M.

    ER  -- Erdos-Renyi G(N, M).
    DES -- degree-preserving double-edge swap: the exact degree sequence AND
           the exact edge count are preserved and the result stays simple.
           (A stub-matching configuration model is not usable here: after
           discarding self-loops and collapsing multi-edges it loses ~24% of
           the edges at these densities, which deflates its clustering and
           spuriously inflates gamma.)
    WS  -- Watts-Strogatz ring lattice with rewiring probability 0.1.
    """
    N, M = U.number_of_nodes(), U.number_of_edges()
    k = max(2, int(round(2 * M / N)))
    out = {}
    for name in ("ER", "DES", "WS"):
        Ls, Cs = [], []
        for i in range(n_rand):
            if name == "ER":
                G = nx.gnm_random_graph(N, M, seed=i)
            elif name == "DES":
                G = nx.double_edge_swap(U.copy(), nswap=10 * M,
                                        max_tries=200 * M, seed=i)
            else:
                G = nx.watts_strogatz_graph(N, k if k % 2 == 0 else k + 1, 0.1, seed=i)
            if nx.is_connected(G):
                Ls.append(nx.average_shortest_path_length(G))
                Cs.append(nx.average_clustering(G))
        out[name] = (float(np.mean(Cs)), float(np.mean(Ls)), len(Cs))
    return out


def lattice_reference_C(U, n_rand=200):
    """Mean clustering of degree-preserving latticised graphs (for omega)."""
    Cs = []
    for i in range(n_rand):
        try:
            L = nx.lattice_reference(U, niter=1, seed=i)
            Cs.append(nx.average_clustering(L))
        except Exception:
            pass
    return float(np.mean(Cs)) if Cs else float("nan")


def guimera_roles(U, communities):
    """Within-module degree z-score and participation coefficient."""
    memb = {v: i for i, c in enumerate(communities) for v in c}
    z, P = {}, {}
    for i, c in enumerate(communities):
        kin = {v: sum(1 for u in U[v] if memb[u] == i) for v in c}
        mu, sd = np.mean(list(kin.values())), np.std(list(kin.values()))
        for v in c:
            z[v] = 0.0 if sd == 0 else (kin[v] - mu) / sd
    for v in U:
        k = U.degree(v)
        if k == 0:
            P[v] = 0.0; continue
        shares = {}
        for u in U[v]:
            shares[memb[u]] = shares.get(memb[u], 0) + 1
        P[v] = 1 - sum((s / k) ** 2 for s in shares.values())
    return z, P


def analyse(name, D, labels):
    U = nx.Graph(D)
    N, Md, Mu = D.number_of_nodes(), D.number_of_edges(), U.number_of_edges()
    deg = dict(U.degree()); kmax = max(deg.values())
    ind, outd = dict(D.in_degree()), dict(D.out_degree())
    ks = np.array(list(deg.values()), dtype=float)
    lscc = max(nx.strongly_connected_components(D), key=len)
    S = D.subgraph(lscc)
    best = max(((modularity(U, c), c) for c in
                (louvain_communities(U, seed=s) for s in range(50))), key=lambda t: t[0])
    Q, comms = best
    C, L = nx.average_clustering(U), nx.average_shortest_path_length(U)
    nulls = null_models(U)
    Clatt = lattice_reference_C(U)
    Cer, Ler, _ = nulls["ER"]
    z, P = guimera_roles(U, comms)
    r = {
        "name": name, "N": N, "Mdir": Md, "Mund": Mu,
        "avg_deg_und": 2 * Mu / N, "avg_out_deg": Md / N,
        "density_dir": nx.density(D), "density_und": nx.density(U),
        "C": C, "transitivity": nx.transitivity(U), "L": L,
        "diameter": nx.diameter(U), "radius": nx.radius(U),
        "reciprocity": nx.reciprocity(D),
        "wcc": nx.number_weakly_connected_components(D),
        "scc": nx.number_strongly_connected_components(D),
        "lscc": len(lscc), "L_dir": nx.average_shortest_path_length(S),
        "diam_dir": nx.diameter(S),
        "assortativity": nx.degree_assortativity_coefficient(U),
        "centralization": sum(kmax - d for d in deg.values()) / ((N - 1) * (N - 2)),
        "heterogeneity": float(ks.std() / ks.mean()),
        "kmax": kmax, "max_core": max(nx.core_number(U).values()),
        "Q": Q, "n_comm": len(comms),
        "communities": [sorted(SHORT[labels[v]] for v in c) for c in comms],
        "nulls": nulls, "C_latt": Clatt,
        "gamma": C / Cer, "lambda": L / Ler, "sigma": (C / Cer) / (L / Ler),
        "omega": (Ler / L) - (C / Clatt),
    }
    ev = nx.eigenvector_centrality_numpy(U)
    bc = nx.betweenness_centrality(U, normalized=True)
    cl = nx.closeness_centrality(U)
    pr = nx.pagerank(D, alpha=0.85)
    r["nodes"] = sorted(
        [{"label": labels[v], "short": SHORT[labels[v]], "k": deg[v], "kin": ind[v],
          "kout": outd[v], "b": bc[v], "c": cl[v], "e": abs(ev[v]), "pr": pr[v],
          "z": z[v], "P": P[v]} for v in D], key=lambda d: -d["e"])
    r["graphs"] = (D, U, comms)
    return r


def _best_layout(U, tries=60):
    """Pick the spring layout (over seeds) that maximises the smallest node gap."""
    N = U.number_of_nodes()
    best, best_score = None, -1.0
    for seed in range(tries):
        pos = nx.spring_layout(U, seed=seed, k=2.2 / np.sqrt(N), iterations=800)
        P = np.array([pos[v] for v in U])
        P = (P - P.min(0)) / np.ptp(P, axis=0).max()
        d = np.linalg.norm(P[:, None, :] - P[None, :, :], axis=-1)
        np.fill_diagonal(d, np.inf)
        score = d.min()
        if score > best_score:
            best_score, best = score, {v: P[i] for i, v in enumerate(U)}
    return best


def _place_labels(ax, U, pos, r=0.052):
    """Offset each label radially away from the layout centroid to limit overlap."""
    C = np.mean(np.array(list(pos.values())), axis=0)
    for v, p in pos.items():
        d = p - C
        n = np.linalg.norm(d)
        d = d / n if n > 1e-9 else np.array([0.0, -1.0])
        x, y = p + r * d
        ha = "left" if d[0] > 0.35 else ("right" if d[0] < -0.35 else "center")
        va = "bottom" if d[1] > 0.2 else ("top" if d[1] < -0.2 else "center")
        ax.text(x, y, SHORT[U.nodes[v]["label"]], ha=ha, va=va, fontsize=4.8,
                color="#1a202c")


def fig_networks(res):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.60))
    for idx, (ax, r) in enumerate(zip(axes, res)):
        D, U, comms = r["graphs"]
        memb = {v: i for i, c in enumerate(comms) for v in c}
        pos = _best_layout(U)
        cols = [[BLUE, ORANGE, GREEN, "#805ad5"][memb[v] % 4] for v in U]
        sizes = [18 + 15 * U.degree(v) for v in U]
        nx.draw_networkx_edges(U, pos, ax=ax, width=0.45, edge_color="#cbd5e0")
        nx.draw_networkx_nodes(U, pos, ax=ax, node_size=sizes, node_color=cols,
                               linewidths=0.4, edgecolors="white")
        _place_labels(ax, U, pos)
        ax.set_title("(%s) %s network ($N=%d$, $M=%d$, $Q=%.3f$)"
                     % ("ab"[idx], r["name"], r["N"], r["Mund"], r["Q"]))
        ax.margins(0.22); ax.axis("off")
    fig.tight_layout(pad=0.4)
    fig.savefig(os.path.join(FIG, "networks.pdf")); plt.close(fig)


def fig_degree(res):
    fig, axes = plt.subplots(1, 2, figsize=(3.4, 1.95))
    ax = axes[0]
    for r, col, mk in zip(res, (BLUE, ORANGE), ("o", "s")):
        ks = np.sort([n["k"] for n in r["nodes"]])
        ccdf = 1.0 - np.arange(len(ks)) / len(ks)
        ax.step(ks, ccdf, where="post", color=col, lw=1.0)
        ax.plot(ks, ccdf, mk, color=col, ms=2.4, ls="none", label=r["name"][:5] + ".")
    ax.set_xlabel("degree $k$"); ax.set_ylabel(r"$P(K \geq k)$")
    ax.set_yscale("log"); ax.legend(frameon=False, loc="lower left", fontsize=5.5,
                                    handletextpad=0.3, borderpad=0.1)
    ax.set_title("(a) degree CCDF", fontsize=7.5)

    ax = axes[1]
    lim = max(n["kin"] for r in res for n in r["nodes"]) + 1.5
    ax.plot([0, lim], [0, lim], color=GREY, lw=0.6, ls="--", zorder=0)
    for r, col, mk in zip(res, (BLUE, ORANGE), ("o", "s")):
        ax.plot([n["kin"] for n in r["nodes"]], [n["kout"] for n in r["nodes"]],
                mk, color=col, ms=3.0, ls="none", alpha=0.85)
        for n in r["nodes"]:
            if abs(n["kin"] - n["kout"]) >= 5:
                ax.annotate(n["short"], (n["kin"], n["kout"]), fontsize=4.6,
                            xytext=(2.5, -0.5), textcoords="offset points",
                            color="#1a202c")
    ax.set_xlim(-0.6, lim); ax.set_ylim(-0.6, lim)
    ax.set_xlabel(r"in-degree $k^{\mathrm{in}}$")
    ax.set_ylabel(r"out-degree $k^{\mathrm{out}}$")
    ax.set_title("(b) dispatchers vs sinks", fontsize=7.5)
    for a in axes:
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
    fig.tight_layout(pad=0.3, w_pad=1.0)
    fig.savefig(os.path.join(FIG, "degree.pdf")); plt.close(fig)


def fig_roles(res):
    fig, ax = plt.subplots(figsize=(3.4, 2.12))
    zs_all = [n["z"] for r in res for n in r["nodes"]]
    lo, hi = min(zs_all), max(zs_all)
    ax.set_ylim(lo - 0.35, hi + 0.75)
    ax.set_xlim(-0.06, 0.75)
    ax.axhline(1.0, color=GREY, lw=0.6, ls="--")
    ax.axvline(0.62, color=GREY, lw=0.6, ls="--")
    for r, col, mk in zip(res, (BLUE, ORANGE), ("o", "s")):
        ax.plot([n["P"] for n in r["nodes"]], [n["z"] for n in r["nodes"]],
                mk, color=col, ms=3.2, ls="none", alpha=0.9, label=r["name"])
        for n in r["nodes"]:
            if n["z"] >= 1.0 or n["P"] < 0.02:
                ax.annotate(n["short"], (n["P"], n["z"]), fontsize=4.6,
                            xytext=(3.0, -1.2), textcoords="offset points",
                            color="#1a202c")
    ax.text(0.30, hi + 0.55, "provincial hubs", fontsize=5.5, color=GREY,
            ha="center", va="center")
    ax.text(0.685, hi + 0.55, "connector hubs", fontsize=5.5, color=GREY,
            ha="center", va="center")
    ax.set_xlabel("participation coefficient $P$")
    ax.set_ylabel("within-module degree $z$")
    ax.legend(frameon=False, loc="lower center", fontsize=5.5, ncol=2,
              handletextpad=0.3, borderpad=0.1, columnspacing=1.0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout(pad=0.3)
    fig.savefig(os.path.join(FIG, "roles.pdf")); plt.close(fig)


def fig_robustness(res):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 1.46))
    curves = {}
    for idx, (ax, r) in enumerate(zip(axes, res)):
        D, U, _ = r["graphs"]
        N = U.number_of_nodes()

        def sweep(order):
            G = U.copy(); ys = [1.0]
            for v in order:
                G.remove_node(v)
                ys.append(len(max(nx.connected_components(G), key=len)) / N
                          if G.number_of_nodes() else 0.0)
            return np.array(ys)

        deg_o = [v for v, _ in sorted(U.degree(), key=lambda t: -t[1])]
        bt = nx.betweenness_centrality(U)
        bt_o = [v for v, _ in sorted(bt.items(), key=lambda t: -t[1])]
        rnd = np.mean([sweep(random.Random(s).sample(list(U), N)) for s in range(300)], axis=0)
        x = np.arange(N + 1) / N
        yd, yb = sweep(deg_o), sweep(bt_o)
        ax.plot(x, yd, "-o", color=ORANGE, ms=2.4, lw=1.0, label="degree-targeted")
        ax.plot(x, yb, "-s", color=GREEN, ms=2.4, lw=1.0, label="betweenness-targeted")
        ax.plot(x, rnd, "--", color=GREY, lw=1.0, label="random (mean of 300)")
        ax.set_xlabel("fraction of nodes removed", fontsize=7)
        ax.set_ylabel("largest component", fontsize=7)
        ax.set_title("(%s) %s" % ("ab"[idx], r["name"]))
        ax.legend(frameon=False, loc="upper right", fontsize=6,
                  handletextpad=0.4, borderpad=0.1)
        ax.set_ylim(0, 1.03)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        half = float(x[np.argmax(yd <= 0.5)]) if (yd <= 0.5).any() else float("nan")
        halfb = float(x[np.argmax(yb <= 0.5)]) if (yb <= 0.5).any() else float("nan")
        halfr = float(x[np.argmax(rnd <= 0.5)]) if (rnd <= 0.5).any() else float("nan")
        curves[r["name"]] = {"f50_degree": half, "f50_betw": halfb, "f50_random": halfr}
    fig.tight_layout(pad=0.4)
    fig.savefig(os.path.join(FIG, "robustness.pdf")); plt.close(fig)
    return curves


def intervention(name, D, labels, add_source_link=False):
    """Section 5, intervention 1: one reverse arc from each of the five most
    sink-like units back to its best-connected source (plus, optionally, one
    inbound arc to a unit that has no in-edges at all)."""
    ind, outd = dict(D.in_degree()), dict(D.out_degree())
    sinks = sorted(D.nodes(), key=lambda v: outd[v] - ind[v])[:5]
    add = []
    for v in sinks:
        srcs = [u for u in D.predecessors(v) if not D.has_edge(v, u)]
        if srcs:
            add.append((v, max(srcs, key=lambda u: D.degree(u))))
    if add_source_link:
        src_only = [v for v in D if ind[v] == 0]
        for v in src_only:
            add.append((max(D.successors(v), key=lambda u: D.degree(u)), v))
    D2 = D.copy(); D2.add_edges_from(add)

    def dstats(G):
        if nx.is_strongly_connected(G):
            return nx.average_shortest_path_length(G), nx.diameter(G), True
        S = G.subgraph(max(nx.strongly_connected_components(G), key=len))
        return nx.average_shortest_path_length(S), nx.diameter(S), False

    L0, d0, sc0 = dstats(D); L1, d1, sc1 = dstats(D2)
    print(f"\n### intervention 1 -- {name} ({len(add)} arcs added)")
    for a, b in add:
        print(f"    {labels[a]}  ->  {labels[b]}")
    print(f"  reciprocity   {nx.reciprocity(D):.4f} -> {nx.reciprocity(D2):.4f}")
    print(f"  directed L    {L0:.4f} -> {L1:.4f}   (strongly connected: {sc0} -> {sc1})")
    print(f"  directed diam {d0} -> {d1}")
    print(f"  arcs          {D.number_of_edges()} -> {D2.number_of_edges()}")


if __name__ == "__main__":
    res = [analyse(n, *load(*p)) for n, p in DATASETS.items()]
    fig_networks(res); fig_degree(res); fig_roles(res)
    rob = fig_robustness(res)
    out = []
    for r in res:
        d = {k: v for k, v in r.items() if k != "graphs"}
        d["robustness"] = rob[r["name"]]
        out.append(d)
    with open(os.path.join(os.path.dirname(FIG), "results.json"), "w") as f:
        json.dump(out, f, indent=2, default=float)
    for d in out:
        print("\n===== %s =====" % d["name"])
        for k in ("N", "Mdir", "Mund", "avg_deg_und", "density_dir", "density_und", "C",
                  "transitivity", "L", "diameter", "radius", "reciprocity", "scc", "lscc",
                  "L_dir", "diam_dir", "assortativity", "centralization", "heterogeneity",
                  "kmax", "max_core", "Q", "n_comm", "C_latt", "gamma", "lambda",
                  "sigma", "omega"):
            v = d[k]
            print("  %-16s %.4f" % (k, v) if isinstance(v, float) else "  %-16s %s" % (k, v))
        print("  nulls:", {k: (round(v[0], 4), round(v[1], 4), v[2]) for k, v in d["nulls"].items()})
        print("  robustness:", {k: round(v, 3) for k, v in d["robustness"].items()})
        for c in d["communities"]:
            print("   -", ", ".join(c))
        print("  top nodes by eigenvector:")
        for n in d["nodes"][:8]:
            print("    %-10s k=%2d kin=%2d kout=%2d b=%.3f c=%.3f e=%.3f pr=%.3f z=%+.2f P=%.2f"
                  % (n["short"], n["k"], n["kin"], n["kout"], n["b"], n["c"], n["e"],
                     n["pr"], n["z"], n["P"]))
    intervention("Emergency", *load(*DATASETS["Emergency"]))
    intervention("Rehabilitation", *load(*DATASETS["Rehabilitation"]),
                 add_source_link=True)
