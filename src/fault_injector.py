"""
fault_injector.py
-----------------
injects configurable drift into a target joint position after a trigger time

models real failure modes — joint wear, calibration decay, external interference
(affectionately called saboteur-chan in the demo)

using KUKA urdf for the sim because it's clean and well documented
(not a KUKA fan hardware-wise — their maintenance is a nightmare — but the model works)
"""

import numpy as np


class FaultInjector:
    """
    Gradually drifts one joint's target position after trigger_time.

    Parameters
    ----------
    joint_index  : which joint to corrupt (0-indexed)
    start_time   : simulation time in seconds when drift begins
    drift_rate   : radians per second of accumulated drift
    max_drift    : cap on total drift (prevents unrealistic values)
    """

    def __init__(
        self,
        joint_index: int,
        start_time: float,
        drift_rate: float = 0.003,
        max_drift: float = 0.15
    ):
        self.joint_index = joint_index
        self.start_time = start_time
        self.drift_rate = drift_rate
        self.max_drift = max_drift
        self._fault_active = False
        self._accumulated_drift = 0.0

    def apply(self, target_positions: np.ndarray, current_time: float) -> np.ndarray:
        """
        Returns modified target_positions with drift applied if active.
        Drift activates at start_time and grows each call.
        """
        positions = target_positions.copy()

        if current_time >= self.start_time:
            if not self._fault_active:
                self._fault_active = True
                print(f"[FAULT] Drift injected on joint {self.joint_index} at t={current_time:.2f}s")

            # Accumulate drift — capped at max_drift
            self._accumulated_drift = min(
                self._accumulated_drift + self.drift_rate * (1 / 240),
                self.max_drift
            )
            positions[self.joint_index] += self._accumulated_drift

        return positions

    @property
    def is_active(self) -> bool:
        return self._fault_active

    @property
    def current_drift(self) -> float:
        return self._accumulated_drift
