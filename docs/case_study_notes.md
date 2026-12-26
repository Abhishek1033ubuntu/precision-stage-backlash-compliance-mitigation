# Case Study Technical Notes: Non-Linear Backlash & Compliance Coupling

**Author:** Abhishek Singh  
**Location:** Rewa, Madhya Pradesh, India  
**ORCID:** https://orcid.org/0009-0004-6913-096X  
**GitHub:** https://github.com/Abhishek1033ubuntu  
**Copyright (c) 2026 Abhishek Singh**

---

## Executive Summary
This in-silico proof-of-concept evaluates coupled non-linear backlash dead-zones, structural compliance, balanced brownfield retrofit materials, mesh reduction, and predictive precision-decay tracking (`project-nest`) for rapid point-to-point (PTP) multi-axis precision stages.

## Key Engineering Results
1. **Balanced Brownfield Retrofit Material Stack:**
   - **Web / Hub:** Al-Li / Ti-6Al-4V (~32% lower inertia than steel, matched shaft CTE).
   - **Toothed Rim:** Case-hardened tool steel + a-C:H:Si / DLC low-friction coating.
   - **Hub-to-Rim Interlayer:** Constrained-Layer Damping (CLD) shim (+60% interfacial damping).

2. **Gated `project-nest` Diagnostics (Transients Filtered):**
   - Sampling only during settled / low-velocity hold windows (`|omega_m| < 0.05 rad/s`, `|omega_l| < 0.05 rad/s`, `t > 0.4 s`) eliminates false alarms from acceleration wind-up:
   - Steel (Healthy, `0.001 rad`): `0.0010 rad` → `NORMAL_RUN`
   - Steel (Worn, `0.015 rad`): `0.0151 rad` → `DEGRADED_WARN`
   - Balanced Retrofit (Worn, `0.015 rad`): `0.0150 rad` → `DEGRADED_WARN`

3. **Coarse–Fine Dual-Stage Actuation (Handover Gate + Anti-Windup):**
   - Coarse Stage Only (Worn Al-Li/DLC): `0.01512 rad` residual error
   - Coarse + Gated Fine Stage: `0.00355 rad` residual error (**4.3× reduction**)
   - `project-nest` Fine-Stage DC Centering Offset: `0.01158 rad` (hidden gear wear signal)

4. **Mesh Reduction & 250,000-Cycle Service-Life Stress Test:**
   - **3-Stage Rotary (Bare Steel):** `DEGRADED_WARN` at **76,152 cycles** | `REPAIR` at **214,428 cycles**
   - **2-Stage Linear + Hybrid (Al-Li/DLC/CLD):** **>250,000 cycles**
   - **1-Stage Linear + Hybrid (Al-Li/DLC/CLD):** **>250,000 cycles**
   - **Service-Life Extension:** **>3.2×** before `DEGRADED_WARN` within the 250k-cycle test envelope.
