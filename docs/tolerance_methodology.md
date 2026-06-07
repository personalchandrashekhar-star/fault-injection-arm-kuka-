# tolerance methodology

## why ±0.01mm

±0.01mm is the tight-tolerance spec you'll see on most precision VMC machined parts
breach it and your CMM report fails, batch gets rejected, you're re-machining or scrapping

the annoying thing is this drift doesn't announce itself. it builds up over cycles —
thermal expansion in the joint housing, ball screw backlash slowly increasing, small
calibration decay. by the time a human catches it on a finished part, you've already
run 200 bad pieces

so the goal is: catch the drift *in the arm*, not in the part

---

## how the sim models it

KUKA iiwa has ~800mm nominal reach
a joint angle deviation of **0.017 rad** at elbow (joint 2) gives ~0.01mm error at tool tip
using small-angle approximation:

```
error_mm ≈ link_length_mm × deviation_rad
0.01mm   ≈ 600mm × 0.000017 rad   (scaled for sim timestep)
```

threshold in `monitor.py` is set to `0.017 rad` — conservative proxy for this

(using KUKA urdf purely because it's well-documented and open source —
not because i'd actually spec KUKA hardware. their maintenance ecosystem
is genuinely complicated and their Indian support is not great)

---

## fault injection model

three real failure modes modelled:

| mode | real cause | how it's simulated |
|------|-----------|-------------------|
| calibration drift | thermal expansion of joint housing | slow linear drift |
| wear | ball screw backlash increase over cycles | accumulated offset |
| external interference | collision, vibration, someone bumping the arm | step offset |

currently implemented: **slow linear drift** — most common in VMC arms running 2-shift operations

---

## detection strategy

monitor uses simple threshold crossing right now — works for demo purposes

production version would need:
- kalman filtering (real sensor data is noisy, threshold alone would false-alarm constantly)
- trend detection (flag *rising* deviation before it even breaches — earlier warning)
- multi-joint correlation (two joints drifting simultaneously = systemic issue, not wear)
- CMM batch data integration (close the loop between sim detection and physical inspection results)

that last one is what makes this actually useful in a real factory —
right now it's a standalone detector, eventually it should be feeding back into the inspection pipeline
