"""Matplotlib charts for the dashboard."""

from pathlib import Path

from matplotlib import font_manager
from matplotlib.figure import Figure

BAR_COLOR = "#FFC24B"
QUIET_BAR_COLOR = "#5E93A4"
TEXT_COLOR = "#EAF3F2"
QUIET_COLOR = "#A9C6CD"
GRID_COLOR = "#24505F"

# Use the same font as the web page.
FONT_FILE = Path(__file__).resolve().parent.parent / "static" / "WorkSans-Regular.ttf"
FONT = font_manager.FontProperties(fname=FONT_FILE)


def _new_chart(row_count, width=6.4):
    """Create an empty horizontal chart whose height suits the number of rows."""
    figure = Figure(figsize=(width, 0.42 * row_count + 0.8), layout="constrained", dpi=200)
    figure.patch.set_alpha(0)        # transparent, so the page colour shows
    axes = figure.subplots()
    axes.patch.set_alpha(0)
    axes.spines[["top", "right", "bottom"]].set_visible(False)
    axes.spines["left"].set_color(GRID_COLOR)
    axes.tick_params(length=0)
    axes.grid(axis="x", color=GRID_COLOR, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.invert_yaxis()              # first row at the top
    return figure, axes


def _finish(axes, x_title):
    """Apply the font and text colours after the bars are drawn."""
    axes.set_xlabel(x_title, color=QUIET_COLOR, fontproperties=FONT, fontsize=9.5)
    for label in axes.get_yticklabels():
        label.set(fontproperties=FONT, fontsize=10.5, color=TEXT_COLOR)
    for label in axes.get_xticklabels():
        label.set(fontproperties=FONT, fontsize=9.5, color=QUIET_COLOR)


def match_chart(matches, target_role):
    """Bars that compare the matching scores. The target role is yellow."""
    figure, axes = _new_chart(len(matches))
    colors = [BAR_COLOR if role == target_role else QUIET_BAR_COLOR for role in matches["role"]]
    bars = axes.barh(matches["role"], matches["score"], height=0.5, color=colors)
    axes.bar_label(bars, fmt="%.0f%%", padding=4, color=TEXT_COLOR,
                   fontproperties=FONT, fontsize=10.5)
    axes.set_xlim(0, 105)
    axes.set_xticks([0, 25, 50, 75, 100])
    _finish(axes, "Match score (%). The yellow bar is your target role.")
    return figure


def roadmap_chart(plan):
    """A timeline: each bar covers the weeks planned for one skill."""
    figure, axes = _new_chart(len(plan), width=4.8)
    axes.barh(plan["skill"], plan["weeks"], left=plan["start_week"] - 1, height=0.5,
              color=BAR_COLOR)
    total = int(plan["end_week"].max())
    for row, item in enumerate(plan.itertuples()):
        unit = "week" if item.weeks == 1 else "weeks"
        axes.text(item.end_week + total * 0.01, row, f"{item.weeks} {unit}", va="center",
                  color=TEXT_COLOR, fontproperties=FONT, fontsize=9.5)
    axes.set_xlim(0, total * 1.22)
    axes.xaxis.get_major_locator().set_params(integer=True)
    _finish(axes, "Weeks from the start")
    return figure
