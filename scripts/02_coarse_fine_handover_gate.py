import os
import numpy as np
import matplotlib.pyplot as plt

os.makedirs("docs/figures", exist_ok=True)

def simulate_coarse_fine_fixed(
    J_m=0.0017, J_l=0.0054, K_t=216.0, C_t=1.28, backlash_half=0.0150,
    Kp_c=12.0, Kd_c=0.45,
    J_f=0.00018, K_flex=12.0, C_flex=0.35,
    Kp_f=25.0, Ki_f=180.0, Kd_f=0.18, u_f_max=15.0,
    dt=0.0002, t_end=3.0
):
    n_steps = int(t_end / dt)
    t = np.linspace(0, t_end, n_steps)
    ref = np.zeros(n_steps)
    ref[(t >= 0.2) & (t < 1.2)] = 1.0
    ref[(t >= 1.2) & (t < 2.2)] = 0.0
    ref[t >= 2.2] = 0.8

    theta_m = np.zeros(n_steps); omega_m = np.zeros(n_steps)
    theta_l = np.zeros(n_steps); omega_l = np.zeros(n_steps)
    x_f = np.zeros(n_steps); v_f = np.zeros(n_steps)
    total_pos = np.zeros(n_steps)
    int_err_f = 0.0

    dist = np.zeros(n_steps)
    dist[(t >= 0.75) & (t < 0.80)] = 0.8

    for i in range(1, n_steps):
        err_c = ref[i-1] - theta_m[i-1]
        u_c = np.clip(Kp_c * err_c - Kd_c * omega_m[i-1], -8.0, 8.0)

        diff = theta_m[i-1] - theta_l[i-1]
        d_diff = omega_m[i-1] - omega_l[i-1]
        if diff > backlash_half:
            T_shaft = K_t * (diff - backlash_half) + C_t * d_diff
        elif diff < -backlash_half:
            T_shaft = K_t * (diff + backlash_half) + C_t * d_diff
        else:
            T_shaft = 0.0

        alpha_m = (u_c - T_shaft - 0.05 * omega_m[i-1]) / J_m
        alpha_l = (T_shaft - 0.04 * omega_l[i-1] - dist[i-1]) / J_l

        omega_m[i] = omega_m[i-1] + alpha_m * dt
        theta_m[i] = theta_m[i-1] + omega_m[i] * dt
        omega_l[i] = omega_l[i-1] + alpha_l * dt
        theta_l[i] = theta_l[i-1] + omega_l[i] * dt

        coarse_err_now = abs(ref[i-1] - theta_l[i-1])
        err_f = ref[i-1] - (theta_l[i-1] + x_f[i-1])

        if coarse_err_now < 0.04:
            int_err_f = np.clip(int_err_f + err_f * dt, -0.02, 0.02)
            u_f = np.clip(Kp_f * err_f + Ki_f * int_err_f - Kd_f * v_f[i-1], -u_f_max, u_f_max)
        else:
            int_err_f = 0.0
            u_f = np.clip(-Kp_f * x_f[i-1] - Kd_f * v_f[i-1], -u_f_max, u_f_max)

        a_f = (u_f - K_flex * x_f[i-1] - C_flex * v_f[i-1] - dist[i-1]) / J_f
        v_f[i] = v_f[i-1] + a_f * dt
        x_f[i] = np.clip(x_f[i-1] + v_f[i] * dt, -0.04, 0.04)
        total_pos[i] = theta_l[i] + x_f[i]

    return t, ref, theta_l, x_f, total_pos, dist

if __name__ == "__main__":
    t, ref, th_coarse, x_fine, total_pos, dist = simulate_coarse_fine_fixed()
    mask = (t >= 0.95) & (t < 1.15)
    print(f"Coarse Stage Only (Worn Al-Li/DLC) Residual Error : {np.mean(np.abs(ref[mask] - th_coarse[mask])):.5f} rad")
    print(f"Coarse + Industrial VCA Fine Stage Residual Error : {np.mean(np.abs(ref[mask] - total_pos[mask])):.5f} rad")
    print(f"[project-nest] Fine-Stage DC Centering Offset     : {np.mean(np.abs(x_fine[mask])):.5f} rad")

    fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    axes[0].plot(t, ref, 'k--', lw=1.2, label='PTP Reference')
    axes[0].plot(t, th_coarse, color='orange', lw=1.4, alpha=0.85, label='Coarse Stage Only (Worn 0.015 rad gap)')
    axes[0].plot(t, total_pos, color='tab:green', lw=1.6, label='Final Tool Tip (Coarse + Gated Fine Stage)')
    axes[0].axvspan(0.75, 0.80, color='gray', alpha=0.18, label='Machining Load Disturbance')
    axes[0].set_ylabel('Position (rad equiv.)')
    axes[0].set_title('Coarse–Fine Dual-Stage (Handover Gate + Anti-Windup)')
    axes[0].legend(loc='upper right'); axes[0].grid(True, alpha=0.3)

    axes[1].plot(t, ref - th_coarse, color='orange', lw=1.2, alpha=0.85, label='Coarse Tracking Error')
    axes[1].plot(t, ref - total_pos, color='tab:green', lw=1.4, label='Final Tip Error (Coarse + Gated Fine)')
    axes[1].plot(t, x_fine, color='tab:blue', lw=1.2, linestyle=':', label='Fine Stroke x_f (project-nest wear signal)')
    axes[1].set_xlabel('Time (s)'); axes[1].set_ylabel('Error / Stroke (rad equiv.)')
    axes[1].set_title('Residual Error Cancellation & Fine-Stage DC Offset')
    axes[1].legend(loc='upper right'); axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig("docs/figures/02_coarse_fine_handover_gate.png", dpi=200)
    plt.close()
