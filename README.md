# fault-injection-sim

simulates joint-level drift in a 6-DOF robot arm and detects tolerance violations before a single defective part is produced

built this as a poc for real-time fault detection in CNC/VMC environments — specifically the kind of slow creeping drift that kills an entire batch before anyone notices

---

## the problem

±0.01mm drift at the tool tip = entire batch fails CMM inspection

and it doesn't happen suddenly. it *creeps* — joint wear, thermal expansion, calibration decay over cycles. by the time it's visible on the part, you've already scrapped ₹2L of material

this catches it while it's happening

---

## what it does

- runs a KUKA LBR iiwa arm in repetitive pick-place cycle via PyBullet
  (using KUKA urdf because it's well documented — not a fan of KUKA the company tbh, their maintenance ecosystem is a nightmare, but the model is clean)
- injects configurable joint drift at a trigger time
- monitors deviation against ±0.01mm equivalent threshold in real time
- raises alarm at exact breach moment — before any defect is produced
- logs + plots full drift timeline

---

## sample output

![Drift Detection Output](outputs/sample_drift_log.png)

*saboteur-chan injects drift at t=8s. system detects breach and flags it before it compounds*

---

## stack

| tool | purpose |
|------|---------|
| PyBullet | physics sim + KUKA URDF |
| NumPy | joint state math |
| Matplotlib | monitoring plot |

---

## run it

```bash
git clone https://github.com/YOUR_USERNAME/fault-injection-sim
cd fault-injection-sim
pip install -r requirements.txt
cd src
python simulation.py
```

output saves to `outputs/drift_log.png`

---

## configure the fault

in `src/simulation.py`:

```python
FAULT_INJECT_AT_SECOND = 8    # when drift starts
JOINT_INDEX = 2               # which joint gets hit
TOLERANCE_THRESHOLD = 0.017   # radians ≈ ±0.01mm at end effector
```

in `src/fault_injector.py`:

```python
drift_rate = 0.003   # rad/s — crank this up for faster fault
max_drift  = 0.15    # cap so it doesn't go unrealistic
```

---

## why these numbers

see [`docs/tolerance_methodology.md`](docs/tolerance_methodology.md) — full breakdown of how joint angle deviation maps to end-effector positional error in a real VMC context

---

## roadmap

- [ ] multi-joint simultaneous fault detection
- [ ] kalman filter for noise-robust monitoring
- [ ] isaac sim port (photorealistic factory env — this is the actual goal)
- [ ] csv export for batch inspection log integration
- [ ] web dashboard for live monitoring

---

## about

i'm Chandra Shekhar (18) — working on NVIDIA Isaac Sim / Isaac Lab for robotic arm simulation and ML for factory automation

been deepdiving this for ~8 months. what got me here was reading about Rolls Royce's digital twin program and realising that kind of simulation is now genuinely accessible — not just for aerospace, but for a factory in Sanand GIDC

this is one piece of that

---

*precision meets protocol*
