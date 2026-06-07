"""
simulation.py
-------------
runs a KUKA LBR iiwa arm in repetitive pick-place cycle via PyBullet
feeds joint state to monitor at each timestep

KUKA urdf used here because it ships with pybullet_data — convenient
(would use a Fanuc or ABB model in a real Indian factory context,
KUKA's maintenance ecosystem is genuinely painful)
"""

import pybullet as p
import pybullet_data
import time
import numpy as np
from fault_injector import FaultInjector
from monitor import ToleranceMonitor

# ── Simulation config ──────────────────────────────────────────────────────────
SIM_DURATION_SECONDS = 20
FAULT_INJECT_AT_SECOND = 8       # when Saboteur-chan strikes
JOINT_INDEX = 2                  # which joint gets the drift
TOLERANCE_THRESHOLD = 0.017      # radians ≈ ±0.01mm equivalent at end effector
TIMESTEP = 1 / 240


def build_scene():
    """Load physics engine, floor, and robot."""
    client = p.connect(p.GUI)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.setGravity(0, 0, -9.81)
    p.setTimeStep(TIMESTEP)

    p.loadURDF("plane.urdf")
    robot_id = p.loadURDF("kuka_iiwa/model.urdf", useFixedBase=True)

    # Simple grey factory-floor texture feel
    p.configureDebugVisualizer(p.COV_ENABLE_SHADOWS, 1)
    p.resetDebugVisualizerCamera(
        cameraDistance=1.5,
        cameraYaw=45,
        cameraPitch=-30,
        cameraTargetPosition=[0, 0, 0.5]
    )
    return client, robot_id


def pick_place_target(t: float) -> np.ndarray:
    """
    Returns a sinusoidal joint target array simulating a
    repetitive pick-and-place motion cycle.
    """
    base = np.array([0.0, 0.4, 0.0, -1.0, 0.0, 0.8, 0.0])
    oscillation = 0.3 * np.sin(2 * np.pi * 0.5 * t)
    base[1] += oscillation
    base[3] += oscillation * 0.5
    return base


def run():
    client, robot_id = build_scene()
    num_joints = p.getNumJoints(robot_id)

    injector = FaultInjector(
        joint_index=JOINT_INDEX,
        start_time=FAULT_INJECT_AT_SECOND,
        drift_rate=0.003       # radians per second — slow creep
    )
    monitor = ToleranceMonitor(
        joint_index=JOINT_INDEX,
        threshold=TOLERANCE_THRESHOLD
    )

    print("\n[SIM] Starting. Fault injects at t={}s\n".format(FAULT_INJECT_AT_SECOND))

    steps = int(SIM_DURATION_SECONDS / TIMESTEP)
    for step in range(steps):
        t = step * TIMESTEP
        target_positions = pick_place_target(t)

        # Apply fault drift on top of clean target
        target_positions = injector.apply(target_positions, t)

        # Send commands to all joints
        for j in range(num_joints):
            p.setJointMotorControl2(
                robot_id, j,
                controlMode=p.POSITION_CONTROL,
                targetPosition=target_positions[j],
                force=500
            )

        p.stepSimulation()

        # Sample actual joint state every 10 steps (≈ 24Hz logging)
        if step % 10 == 0:
            joint_state = p.getJointState(robot_id, JOINT_INDEX)
            actual_pos = joint_state[0]
            clean_target = pick_place_target(t)[JOINT_INDEX]
            deviation = abs(actual_pos - clean_target)
            monitor.record(t, deviation)

        time.sleep(TIMESTEP)

    monitor.plot_and_save("outputs/drift_log.png")
    p.disconnect(client)
    print("\n[SIM] Complete. Output saved to outputs/drift_log.png")


if __name__ == "__main__":
    run()
