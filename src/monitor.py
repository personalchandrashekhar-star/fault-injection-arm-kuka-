"""
monitor.py
----------
Records joint deviation over time and raises an alarm
when deviation crosses the tolerance threshold.
Saves a plot matching industrial monitoring aesthetics.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


class ToleranceMonitor:
    """
    Tracks deviation of a single joint from its clean target.
    Logs fault detection timestamp when threshold is breached.

    Parameters
    ----------
    joint_index : joint being monitored
    threshold   : deviation (radians) that triggers alarm
    """

    def __init__(self, joint_index: int, threshold: float):
        self.joint_index = joint_index
        self.threshold = threshold

        self._times = []
        self._deviations = []
        self._alarm_time = None
        self._alarm_triggered = False

    def record(self, t: float, deviation: float):
        """Log a single timestep reading."""
        self._times.append(t)
        self._deviations.append(deviation)

        if not self._alarm_triggered and deviation > self.threshold:
            self._alarm_triggered = True
            self._alarm_time = t
            print(f"\n⚠️  [ALARM] Tolerance breach detected at t={t:.2f}s")
            print(f"   Joint {self.joint_index} deviation: {deviation:.4f} rad")
            print(f"   Threshold: {self.threshold:.4f} rad\n")

    def plot_and_save(self, output_path: str):
        """Render and save the deviation timeline chart."""
        times = np.array(self._times)
        devs = np.array(self._deviations)

        fig, ax = plt.subplots(figsize=(12, 5))
        fig.patch.set_facecolor("#0d0d0d")
        ax.set_facecolor("#0d0d0d")

        # ── Deviation line ─────────────────────────────────────────────────────
        ax.plot(times, devs, color="#00aaff", linewidth=1.8,
                label="Joint deviation", zorder=3)

        # ── Threshold line ─────────────────────────────────────────────────────
        ax.axhline(self.threshold, color="#ff6600", linewidth=1.2,
                   linestyle="--", label=f"Tolerance limit (±0.01mm equiv.)", zorder=2)

        # ── Safe / danger fill ─────────────────────────────────────────────────
        ax.fill_between(times, devs, self.threshold,
                        where=(devs > self.threshold),
                        color="#ff0000", alpha=0.25, label="Breach zone")

        # ── Alarm marker ───────────────────────────────────────────────────────
        if self._alarm_time is not None:
            ax.axvline(self._alarm_time, color="#ff0000", linewidth=1.5,
                       linestyle=":", zorder=4)
            ax.annotate(
                f"⚠ FAULT DETECTED\nt = {self._alarm_time:.1f}s",
                xy=(self._alarm_time, self.threshold),
                xytext=(self._alarm_time + 0.5, self.threshold * 2.2),
                color="#ff4444",
                fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#ff4444"),
                fontfamily="monospace"
            )

        # ── Styling ────────────────────────────────────────────────────────────
        ax.set_title(
            "Joint Drift Monitor — Fault Injection Simulation",
            color="white", fontsize=13, pad=12, fontfamily="monospace"
        )
        ax.set_xlabel("Time (s)", color="#888888", fontsize=10)
        ax.set_ylabel("Deviation (rad)", color="#888888", fontsize=10)
        ax.tick_params(colors="#555555")
        for spine in ax.spines.values():
            spine.set_edgecolor("#333333")

        legend = ax.legend(facecolor="#1a1a1a", edgecolor="#333333",
                           labelcolor="white", fontsize=9)

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, facecolor=fig.get_facecolor())
        plt.close()
        print(f"[MONITOR] Plot saved → {output_path}")
