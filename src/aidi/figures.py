"""Figures of the thesis (Figures 1–4 and D1) in Frankfurt School colours.

Chart types are inspired by the DAX DIGITAL MONITOR 2026 (Stein et al., 2026). The figures are set in Times at
the width of the text block (15 cm), so they are printed at 100 % and the lettering matches the body text.
Titles are given by the captions in the thesis, not inside the figures. Each figure is saved as PNG and PDF.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from matplotlib.colors import LinearSegmentedColormap

from aidi.config import FIGURES_DIR, META_DIR
from aidi.descriptives import country_label, exact_density

WIDTH = 15 / 2.54  # text width in inches
# Frankfurt School corporate colours (theme of the official FS PowerPoint template)
FS_BLUE, FS_NAVY, FS_CYAN = "#002eff", "#002d49", "#a0ffff"
BLUES = [FS_NAVY, FS_BLUE, "#7f96ff", FS_CYAN]
CATEGORIES = [("D_ai_core", "AI Core"), ("D_gen_ai", "Generative AI"),
              ("D_ai_governance", "AI Governance / Responsible AI"), ("D_ai_risk_reg", "AI Risk / Regulation")]
# short labels for the top-15 chart and the scatter plot: first word of the Bloomberg name, with these exceptions
SHORT = {"Ubs": "UBS", "Banca": "Banca Transilvania", "Bawag": "BAWAG", "Natwest": "NatWest",
         "Finecobank": "FinecoBank", "Ringkjoebing": "Ringkjøbing", "Nova": "NLB", "Aib": "AIB",
         "Mbank": "mBank", "Lion": "Lion Finance", "Caixabank": "CaixaBank", "Islandsbanki": "Íslandsbanki", "Hsbc": "HSBC", "Sparebank": "SpareBank 1 Sør-Norge"}
FULL = {"ING BANK SLASKI SA": "ING Bank Śląski", "ING GROEP NV": "ING Groep",
        "BANCO SANTANDER SA": "Banco Santander"}
LEGAL_FORM = r"\s+(SA|AG|plc|SpA|AB|ASA|Oyj|Nyrt\.|a\.s\.|hf\.|A/S|AS|NV|Abp|Group|Holdings|Bank Group|DD)"

plt.rcParams.update({"font.family": "Times New Roman", "mathtext.fontset": "stix", "font.size": 11,
                     "axes.labelsize": 11, "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.fontsize": 10,
                     "axes.spines.top": False, "axes.spines.right": False})


def short_name(name):
    if name in FULL:
        return FULL[name]
    word = str(name).title().split()[0]
    return SHORT.get(word, word)


def _save(fig, name, tight=True):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    if tight:
        fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, dpi=300)
    fig.savefig((FIGURES_DIR / name).with_suffix(".pdf"))
    return fig


def categories(d):
    """Figure 1: mean mentions per 10,000 words by category."""
    ordered = sorted(CATEGORIES, key=lambda c: -d[c[0]].mean())
    means = [d[c].mean() for c, _ in ordered]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    bars = ax.bar([label.replace(" / ", " /\n") for _, label in ordered], means, color=FS_NAVY, width=0.6)
    for bar, v in zip(bars, means):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.03, f"{v:.2f}", ha="center", color=FS_NAVY)
    ax.set_ylabel("Mentions per 10,000 words")
    return _save(fig, "fig1_categories.png")


def by_country(d):
    """Figure 2: AIDI of every bank by country; countries sorted by mean, mean as a bar, banks as points."""
    d = d.assign(land=d["country"].map(country_label))
    order = d.groupby("land")["AIDI"].agg(["mean", "size"]).sort_values("mean")
    fig, ax = plt.subplots(figsize=(WIDTH, 5.2))
    y = np.arange(len(order))
    ax.barh(y, order["mean"], color=FS_CYAN, height=0.6, label="Country mean")
    for yy, land in zip(y, order.index):
        v = d.loc[d.land == land, "AIDI"]
        ax.scatter(v, np.full(len(v), yy), s=12, color=FS_BLUE, zorder=3, label="Bank" if yy == 0 else None)
    ax.set_yticks(y, [f"{c} ({n})" for c, n in zip(order.index, order["size"])])
    ax.set_xlabel("AI Disclosure Index (mentions per 10,000 words)")
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower right")
    return _save(fig, "fig2_countries.png")


def top_banks(d, n=15):
    """Figure 3: category composition of the index for the banks with the highest AIDI."""
    top = d.nlargest(n, "AIDI").iloc[::-1]
    fig, ax = plt.subplots(figsize=(WIDTH, 4.4))
    left, y = np.zeros(len(top)), np.arange(len(top))
    for (col, label), colour in zip(CATEGORIES, BLUES):
        ax.barh(y, top[col].values, left=left, color=colour, label=label, height=0.65)
        left += top[col].values
    ax.set_yticks(y, top["name"].map(short_name))
    for yy, v, total in zip(y, left, exact_density(top["hits"], top["words"])):  # rounded once, as in Table B1
        ax.text(v + 0.1, yy, f"{total:.2f}", va="center", fontsize=10, color=FS_NAVY)
    ax.set_xlabel("Mentions per 10,000 words")
    ax.legend(ncol=2, frameon=False, loc="upper center", bbox_to_anchor=(0.4, -0.13))
    return _save(fig, "fig3_top15.png")


def scatter(d):
    """Figure 4: P/B against AIDI with the OLS line of model (0)."""
    fit = smf.ols("pb ~ AIDI", d).fit()
    fig, ax = plt.subplots(figsize=(WIDTH, 3.6))
    ax.scatter(d.AIDI, d.pb, s=16, color=FS_NAVY)
    x = np.linspace(0, d.AIDI.max(), 50)
    ax.plot(x, fit.params.iloc[0] + fit.params.iloc[1] * x, color=FS_NAVY, lw=1)
    offset = {"NatWest": (-17, -13), "Ringkjøbing": (4, 5), "BAWAG": (4, -11)}  # keep labels off the line and apart
    for _, row in d[(d.AIDI > 6.5) | (d.pb > 3)].iterrows():
        name = short_name(row["name"])
        ax.annotate(name, (row.AIDI, row.pb), xytext=offset.get(name, (4, 3)), textcoords="offset points", fontsize=10)
    ax.text(0.97, 0.06, f"$R^2$ = {fit.rsquared:.2f}", transform=ax.transAxes, ha="right", color=FS_NAVY,
            bbox=dict(boxstyle="round", fc="white", ec=FS_NAVY))
    ax.set_xlabel("AI Disclosure Index (mentions per 10,000 words)")
    ax.set_ylabel("Price-to-book ratio")
    ax.grid(axis="y", color="#e5e5e5")
    return _save(fig, "fig4_scatter.png")


def heatmap(d):
    """Figure D1: all banks by category, sorted by the AIDI, in two panels side by side."""
    names = pd.read_csv(META_DIR / "bank_names.csv").set_index("bloomberg_name")["short_name"]
    label = d["name"].map(names).fillna(d["name"].map(short_name))
    label = label.replace({r" Of ": " of ", r"Bpm": "BPM", r"Banco De ": "Banco de "}, regex=True)
    for _ in range(3):  # suffixes can be stacked, e.g. "Group Holdings plc"
        label = label.str.replace(LEGAL_FORM + "$", "", regex=True)
    label = label.replace({"Banco Bilbao Vizcaya Argentaria (BBVA)": "BBVA", "Skandinaviska Enskilda Banken (SEB)": "SEB",
                           "Banca Monte dei Paschi di Siena": "Monte dei Paschi", "Banco di Desio e della Brianza": "Banco Desio",
                           "BRD – Groupe Société Générale": "BRD", "Bank Handlowy w Warszawie": "Bank Handlowy",
                           "Raiffeisen Bank International": "Raiffeisen Bank Int.", "Banque Cantonale de Genève": "BC de Genève",
                           "Banque Cantonale Vaudoise": "BC Vaudoise"})
    d = d.assign(label=label).sort_values("AIDI", ascending=False).reset_index(drop=True)
    d["label"] = [f"{i + 1}. {n}" for i, n in enumerate(d["label"])]
    cmap = LinearSegmentedColormap.from_list("fs", ["#ffffff", FS_CYAN, FS_BLUE, FS_NAVY])
    cols = [c for c, _ in CATEGORIES]
    heads = ["Core", "Gen.\nAI", "Gov.", "Risk /\nReg.", "AIDI"]
    half = (len(d) + 1) // 2
    fig = plt.figure(figsize=(WIDTH, 8.9))
    for k, part in enumerate([d.iloc[:half], d.iloc[half:]]):
        ax = fig.add_axes([0.266 + k * 0.498, 0.01, 0.232, 0.93])  # 27 % of the width for names, 23 % for cells
        words = part["words"].to_numpy()[:, None]
        values = exact_density(np.rint(part[cols].to_numpy() * words / 1e4), words)  # from the integer hit counts
        total = exact_density(part["hits"], part["words"]).to_numpy()
        ax.imshow(values, cmap=cmap, vmin=0, vmax=4, aspect="auto", extent=(-0.5, 3.5, len(part) - 0.5, -0.5))
        for r, row in enumerate(values):
            for c, v in enumerate(row):
                ax.text(c, r, f"{v:.1f}", ha="center", va="center", fontsize=9, color="white" if v > 2 else "black")
            ax.text(4.2, r, f"{total[r]:.2f}", ha="center", va="center", fontsize=9,
                    color=FS_NAVY, weight="bold")
        ax.set_xlim(-0.5, 4.7)
        ax.set_ylim(half - 0.5, -0.5)
        ax.set_yticks(range(len(part)), part["label"], fontsize=9)
        ax.set_xticks(range(5), heads, fontsize=8.5)
        ax.xaxis.tick_top()
        ax.tick_params(length=0)
        for side in ax.spines.values():
            side.set_visible(False)
    return _save(fig, "figD1_heatmap.png", tight=False)
