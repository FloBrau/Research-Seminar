import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# in collab give excel files for CI results when running, change when not using drive
I_csv, gamma_csv, outputloc = sys.argv[1], sys.argv[2], sys.argv[3]

# design choices, change for other looks
width_1, height_1 = 6.8, 3.3  # scale table
width_1_nt, height_1_nt = 6.6, 2.75 # scale not table
ratio_tab = [1.35, 1] # graph to table
tab_gab = 0.06
fo = "Arial"
ax_font, title_font, tab_font = 9, 9, 8
colorai, colorno = "#DA7445", "#666666" # colors come from other figures, change both to match
colort, colora, colorg, colors, colorb = "#1F2933", "#7B8794", "#E4E7EB", "#F3F5F7", "#666666"
width_line, mark_siz = 1.6, 3.5
titles = {"I_mean": "Mean I per year",
    "I_diff": "AI minus non-AI, with 95% interval",
    "gamma_mean": "Citation concentration per year",
    "gamma_diff": "AI minus non-AI, with 95% interval",
    "A_pop": "Engineering population per year",
    "A_share": "AI share in the sample",}
ticks_y = 2
DPI = 300

# data from means usw, for CIs check result files
# everything rounded for better size
years = list(range(2015, 2026))
# mean Is
I_ai = [0.680, 0.674, 0.685, 0.694, 0.698, 0.705, 0.720, 0.727, 0.732, 0.729, 0.735]
I_nai = [0.608, 0.611, 0.619, 0.629, 0.637, 0.652, 0.668, 0.674, 0.680, 0.684, 0.690]
# gammas in 1e-6
gamma_ai = [20.5, 24.3, 20.3, 50.0, 57.4, 51.5, 47.9, 41.2, 31.5, 26.1, 22.7]
gamma_nai = [1.29, 1.27, 1.16, 1.09, 1.08, 1.05, 0.92, 0.90, 1.05, 0.96, 0.97]
# sample numbers
population = [150349, 159722, 171827, 202846, 234952, 270672, 292669, 313580, 331537, 372125, 390712]
n_sample = [14665, 14721, 14741, 14746, 14799, 14849, 14904, 14920, 14926, 14917, 14953]
n_ai = [345, 334, 395, 498, 713, 831, 910, 1097, 1237, 1448, 1557]

plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": fo, "font.size": ax_font,
                     "axes.edgecolor": colora, "axes.labelcolor": colort, "xtick.color": colort, "ytick.color": colort,
                     "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})

# help for figs

def read(path):
    d = pd.read_csv(path, sep=";", index_col=0)
    pooled = d.loc["pooled"]
    d = d.drop("pooled"); d.index = d.index.astype(int)
    return d, pooled

def decorate(ax, key):
    ax.set_title(titles[key], loc="left", fontsize=title_font, fontweight="bold")
    ax.set_xlabel("year")
    ax.grid(axis="y", color=colorg, lw=0.8); ax.set_axisbelow(True)
    ax.set_xticks(range(2015, 2026, ticks_y))

# saves both pdf & png, rather stick to pdf for better overleaf solution
def save(fig, name):
    fig.savefig(f"{outputloc}/{name}.pdf", bbox_inches="tight")
    fig.savefig(f"{outputloc}/{name}.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)

def table(ax, header, rows, pooled=None, note=None, cols=(0.02, 0.62, 0.98), nslots=13):
    """Text table in an empty axes. header = [(text, colour)], rows = list of lists of strings."""
    ax.set_xlim(0, 1); ax.set_ylim(nslots, 0); ax.axis("off")
    align = lambda j: "right" if j else "left"
    for j, (h, colour) in enumerate(header):
        ax.text(cols[j], 0.5, h, ha=align(j), va="center", fontsize=tab_font, fontweight="bold", color=colour)
    ax.plot([0, 1], [1, 1], color=colora, lw=0.8)
    for i, r in enumerate(rows):
        y = i + 1.5
        if i % 2 == 1:
            ax.add_patch(plt.Rectangle((0, y - 0.5), 1, 1, color=colors, lw=0))
        for j, v in enumerate(r):
            ax.text(cols[j], y, v, ha=align(j), va="center", fontsize=tab_font, color=colort)
    if pooled:
        y = len(rows) + 1.5
        ax.plot([0, 1], [y - 0.5, y - 0.5], color=colora, lw=0.8)
        for j, v in enumerate(pooled):
            ax.text(cols[j], y, v, ha=align(j), va="center", fontsize=tab_font, fontweight="bold", color=colort)
    if note:
        ax.text(1, -0.35, note, ha="right", va="bottom", fontsize=tab_font - 0.5, color=colora, style="italic")

def graph_and_table():
    fig = plt.figure(figsize=(width_1, height_1))
    gs = fig.add_gridspec(1, 2, ratio_tab=ratio_tab, tab_gab=tab_gab)
    return fig, fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])

# actual figures here

def mean_figure(name, key, ai, non, fmt_ai, fmt_non, ylabel, ylim, log=False, note=None):
    fig, ax, tab = graph_and_table()
    ax.plot(years, ai, "-o", color=colorai, ms=mark_siz, lw=width_line)
    ax.plot(years, non, "-o", color=colorno, ms=mark_siz, lw=width_line)
    ax.text(2025.25, ai[-1], "AI", color=colorai, va="center", fontweight="bold")
    ax.text(2025.25, non[-1], "non-AI", color=colorno, va="center", fontweight="bold")
    if log:
        ax.set_yscale("log"); ax.set_yticks([1, 10, 100]); ax.set_yticklabels(["1", "10", "100"])
    ax.set_ylim(*ylim); ax.set_xlim(2014.6, 2027.2); ax.set_ylabel(ylabel); decorate(ax, key)
    rows = [[str(y), fmt_ai.format(u), fmt_non.format(v)] for y, u, v in zip(years, ai, non)]
    table(tab, [("Year", colort), ("AI", colorai), ("non-AI", colorno)], rows, note=note)
    save(fig, name)

def diff_figure(name, key, d, pooled, scale, digits, ylabel, ymax, note=None):
    fig, ax, tab = graph_and_table()
    ax.axhline(0, color=colora, lw=0.9)
    ax.fill_between([2014.6, 2025.6], pooled.ci_lower * scale, pooled.ci_upper * scale, color=colorai, alpha=0.12, lw=0)
    ax.hlines(pooled["delta"] * scale, 2014.6, 2025.6, color=colorai, ls="--", lw=1)      # pooled estimate
    ax.errorbar(d.index, d["delta"] * scale, yerr=[(d["delta"] - d["ci_lower"]) * scale, (d["ci_upper"] - d["delta"]) * scale],
                fmt="o", color=colorai, ms=mark_siz, lw=1.2, capsize=2.2)
    ax.set_ylim(0, ymax); ax.set_xlim(2014.6, 2027.2); ax.set_ylabel(ylabel); decorate(ax, key)
    f = lambda v: f"{v * scale:.{digits}f}"
    rows = [[str(y), f(d.loc[y, "delta"]), f"{f(d.loc[y, 'ci_lower'])} to {f(d.loc[y, 'ci_upper'])}"] for y in years]
    pool = ["pooled", f(pooled["delta"]), f"{f(pooled['ci_lower'])} to {f(pooled['ci_upper'])}"]
    table(tab, [("Year", colort), ("Diff.", colort), ("95% interval", colort)], rows, pooled=pool, note=note, cols=(0.02, 0.42, 0.98))
    save(fig, name)


def sample_figure(name):
    share = [100 * a / b for a, b in zip(n_ai, n_sample)]
    fig, (a, b) = plt.subplots(1, 2, figsize=(width_1_nt, height_1_nt), gridspec_kw={"tab_gab": 0.32})
    a.bar(years, [x / 1000 for x in population], color=colorb, width=0.7)
    a.set_ylabel("engineering articles (thousands)"); a.set_ylim(0, 440); decorate(a, "A_pop")
    for i in (0, -1):
        a.text(years[i], population[i] / 1000 + 8, f"{population[i] / 1000:.0f}", ha="center", fontsize=8, color=colort)
    b.plot(years, share, "-o", color=colorai, ms=mark_siz, lw=width_line)
    b.text(2015.15, share[0] + 0.8, f"{share[0]:.1f} %", ha="left", fontsize=8, color=colorai)
    b.text(2025, share[-1] + 0.7, f"{share[-1]:.1f} %", ha="center", fontsize=8, color=colorai)
    b.text(
    0.04, 0.96,
    "n = 163,141\n"
    "AI: 9,365 (5.7%)\n"
    "non-AI: 153,775 (94.3%)",
    transform=b.transAxes,
    ha="left", va="top",
    fontsize=6.5,
    color="black",
    linespacing=1.25,
    bbox=dict(
        boxstyle="round,pad=0.25",
        facecolor="white",
        edgecolor=colorg,
        alpha=0.9
    )
    )
    b.set_ylabel("share of AI articles (%)"); b.set_ylim(0, 12.5); decorate(b, "A_share")
    save(fig, name)

# create

dI, pI = read(I_csv)
dG, pG = read(gamma_csv)
sample_figure("fig_A_sample")
mean_figure("fig_I_mean", "I_mean", I_ai, I_nai, "{:.3f}", "{:.3f}", "mean Integration Score $I$", (0.58, 0.76))
diff_figure("fig_I_diff", "I_diff", dI, pI, 1, 3, r"$\Delta I$ (AI $-$ non-AI)", 0.095)
mean_figure("fig_gamma_mean", "gamma_mean", gamma_ai, gamma_nai, "{:.1f}", "{:.2f}", r"$\gamma$ ($\times 10^{-6}$, log scale)", (0.6, 120),
            log=True, note=r"values in $10^{-6}$")
diff_figure("fig_gamma_diff", "gamma_diff", dG, pG, 1e6, 1, r"$\Delta\gamma$ ($\times 10^{-6}$, AI $-$ non-AI)", 80, note=r"values in $10^{-6}$")
print("saved to", outputloc)