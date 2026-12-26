import os
import numpy as np
import matplotlib.pyplot as plt

os.makedirs("docs/figures", exist_ok=True)

def simulate_stage(J_m=0.0020, J_l=0.0080, K_t=180.0, C_t=0.80, backlash_half=0.0010,
                   Kp=12.0, Kd=0.45, dt=0.0005, t_end=3.0):
    n_steps = int(t_end / dt)
    t = np.linspace(0, t_end, n_steps)
    ref = np.zeros(n_steps)
    ref[(t >= 0.2) & (t < 1.2)] = 1.0
    ref[(t >= 1.2) & (t < 2.2)] = 0.0
    ref[t >= 2.2] = 0.8

    theta_m = np.zeros(n_steps)
    omega_m = np.zeros(n_steps)
    theta_l = np.zeros(n_steps)
    omega_l = np.zeros(n_steps)
    delta = np.zeros(n_steps)

    for i in range(1, n_steps):
        err = ref[i-1] - theta_m[i-1]
        u = np.clip(Kp * err - Kd * omega_m[i-1], -8.0, 8.0)

        diff = theta_m[i-1] - theta_l[i-1]
        d_diff = omega_m[i-1] - omega_l[i-1]
        if diff > backlash_half:
            T_shaft = K_t * (diff - backlash_half) + C_t * d_diff
        elif diff < -backlash_half:
            T_shaft = K_t * (diff + backlash_half) + C_t * d_diff
        else:
            T_shaft = 0.0

        alpha_m = (u - T_shaft - 0.05 * omega_m[i-1]) / J_m
        alpha_l = (T_shaft - 0.04 * omega_l[i-1]) / J_l

        omega_m[i] = omega_m[i-1] + alpha_m * dt
        theta_m[i] = theta_m[i-1] + omega_m[i] * dt
        omega_l[i] = omega_l[i-1] + alpha_l * dt
        theta_l[i] = theta_l[i-1] + omega_l[i] * dt
        delta[i] = abs(theta_m[i] - theta_l[i])

    return t, ref, theta_m, omega_m, theta_l, omega_l, delta

def project_nest_gated(t, om_m, om_l, delta, warn_thresh=0.008, decel_thresh=0.020):
    settled_mask = (np.abs(om_m) < 0.05) & (np.abs(om_l) < 0.05) & (t > 0.4)
    val = np.percentile(delta[settled_mask], 95) if np.any(settled_mask) else 0.0
    if val >= decel_thresh:
        state = "CONTROLLED_DECEL"
    elif val >= warn_thresh:
        state = "DEGRADED_WARN"
    else:
        state = "NORMAL_RUN"
    return val, state

if __name__ == "__main__":
    t, ref, th_m_a, om_m_a, th_l_a, om_l_a, d_a = simulate_stage(0.0020, 0.0080, 180.0, 0.80, 0.0010)
    _, _, th_m_b, om_m_b, th_l_b, om_l_b, d_b = simulate_stage(0.0020, 0.0080, 180.0, 0.80, 0.0150)
    _, _, th_m_c, om_m_c, th_l_c, om_l_c, d_c = simulate_stage(0.0017, 0.0054, 216.0, 1.28, 0.0150)

    for name, om_m, om_l, d in [
        ("Steel (Healthy)", om_m_a, om_l_a, d_a),
        ("Steel (Worn)", om_m_b, om_l_b, d_b),
        ("Balanced Retrofit (Worn)", om_m_c, om_l_c, d_c),
    ]:
        val, state = project_nest_gated(t, om_m, om_l, d)
        print(f"[project-nest] {name:26s} | Measured Dead-Zone = {val:.4f} rad | State: {state}")

    fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    axes[0].plot(t, ref, 'k--', lw=1.2, label='PTP Reference')
    axes[0].plot(t, th_l_a, label='Steel Healthy', lw=1.5)
    axes[0].plot(t, th_l_b, label='Steel Worn (Ringing)', lw=1.5, alpha=0.85)
    axes[0].plot(t, th_l_c, label='Balanced Retrofit (Al-Li + DLC + CLD)', lw=1.5)
    axes[0].set_ylabel('Load Position (rad)')
    axes[0].set_title('Multi-Axis Stage: Balanced Retrofit Upgrade vs. Baseline Steel')
    axes[0].legend(loc='upper right'); axes[0].grid(True, alpha=0.3)

    axes[1].plot(t, d_a, label='Steel Healthy |delta|')
    axes[1].plot(t, d_b, label='Steel Worn |delta|')
    axes[1].plot(t, d_c, label='Balanced Retrofit |delta|')
    axes[1].axhline(0.008, color='orange', linestyle='--', lw=1.1, label='DEGRADED_WARN (0.008 rad)')
    axes[1].axhline(0.020, color='red', linestyle='--', lw=1.1, label='CONTROLLED_DECEL (0.020 rad)')
    axes[1].set_xlabel('Time (s)'); axes[1].set_ylabel('Encoder Delta |theta_m - theta_l| (rad)')
    axes[1].set_title('Gated project-nest Precision Decay Signature (Transients Filtered)')
    axes[1].legend(loc='upper right'); axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig("docs/figures/01_baseline_vs_balanced_retrofit.png", dpi=200)
    plt.close()
