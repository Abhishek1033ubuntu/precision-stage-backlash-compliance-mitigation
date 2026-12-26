import os
import numpy as np
import matplotlib.pyplot as plt

os.makedirs("docs/figures", exist_ok=True)

def simulate_backlash_wear(n_cycles=250_000, n_meshes=3, b0_per_mesh=0.0005,
                           wear_rate_per_cycle=2.8e-8, coating_factor=1.0,
                           damping_shock_factor=1.0):
    cycles = np.linspace(0, n_cycles, 500)
    b_initial = n_meshes * b0_per_mesh
    effective_rate = n_meshes * wear_rate_per_cycle * coating_factor * damping_shock_factor
    total_backlash = b_initial + effective_rate * cycles + 0.12 * (effective_rate * cycles)**1.35
    return cycles, total_backlash

def find_service_life(cycles, backlash, threshold):
    idx = np.where(backlash >= threshold)[0]
    return int(cycles[idx[0]]) if len(idx) > 0 else None

if __name__ == "__main__":
    cycles, b_3stage = simulate_backlash_wear(n_meshes=3, coating_factor=1.0, damping_shock_factor=1.0)
    _, b_2stage = simulate_backlash_wear(n_meshes=2, coating_factor=0.35, damping_shock_factor=0.72)
    _, b_1stage = simulate_backlash_wear(n_meshes=1, coating_factor=0.35, damping_shock_factor=0.72)

    WARN_THRESH, REPAIR_THRESH = 0.008, 0.020
    for name, b in [
        ("3-Stage Rotary (Bare Steel)", b_3stage),
        ("2-Stage Linear + Hybrid (Al-Li/DLC/CLD)", b_2stage),
        ("1-Stage Linear + Hybrid (Al-Li/DLC/CLD)", b_1stage),
    ]:
        tw = find_service_life(cycles, b, WARN_THRESH)
        tr = find_service_life(cycles, b, REPAIR_THRESH)
        print(f"{name:40s} | WARN: {f'{tw:,}' if tw else '>250,000'} | REPAIR: {f'{tr:,}' if tr else '>250,000'}")

    plt.figure(figsize=(10.5, 5.5))
    plt.plot(cycles / 1000, b_3stage, color='tab:red', lw=2.0, label='3-Stage Rotary (Bare Steel)')
    plt.plot(cycles / 1000, b_2stage, color='tab:orange', lw=2.0, label='2-Stage Linear + Hybrid (Al-Li/DLC/CLD)')
    plt.plot(cycles / 1000, b_1stage, color='tab:green', lw=2.0, label='1-Stage Linear + Hybrid (Al-Li/DLC/CLD)')
    plt.axhline(WARN_THRESH, color='goldenrod', linestyle='--', lw=1.3, label='DEGRADED_WARN (0.008 rad)')
    plt.axhline(REPAIR_THRESH, color='crimson', linestyle='--', lw=1.3, label='CONTROLLED_DECEL / Repair Limit (0.020 rad)')
    plt.xlabel('Operating Cycles (thousands of rapid PTP reversals)')
    plt.ylabel('Total Accumulated Dead-Zone Backlash (rad)')
    plt.title('Service-Lifetime Stress Test: Gear-Train Mesh Reduction + Hybrid Materials')
    plt.legend(loc='upper left'); plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("docs/figures/03_wear_service_life_stress_test.png", dpi=200)
    plt.close()
