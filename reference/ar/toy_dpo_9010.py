"""
Toy check of the "90/10 question": where does DPO(-Positive) converge when a
soft rule A -> B has real confidence 0.9?

Setting: ONE context x (think: all other columns of a row inside region A),
two candidate values for column B: b (=Married) and b' (=Never-married).
The policy is a free softmax over {b, b'}, so the only thing that matters is the
log-odds u = log pi(b|x) - log pi(b'|x).  pi_ref is the frozen SFT model.

Loss per pair (chosen c, rejected r, soft label q), matching ReTabSyn's
DPOPositiveTrainer (TRL sigmoid loss + lambda * relu(ref_c - pol_c)):
    m    = (log pi(c) - log pi(r)) - (log pi_ref(c) - log pi_ref(r))
    loss = -q*log s(beta*m) - (1-q)*log s(-beta*m) + lam*relu(log pi_ref(c) - log pi(c))
Hard DPO is q = 1.

We minimise the EXPECTED loss over the pair mixture with plain gradient
descent on u and report the confidence pi(b|x) it converges to.
This isolates the population fixed point; real training (shared parameters,
3 epochs, finite lr) only approximates it.
"""
import numpy as np

def sig(z):
    return 1.0 / (1.0 + np.exp(-z))

def logit(p):
    return np.log(p) - np.log1p(-p)

def run(p_ref, pairs, beta=0.1, lam=0.1, lr=0.5, steps=200_000, record=()):
    """pairs: list of (weight, chosen, q) with chosen in {'b','bp'}; rejected is the other value."""
    u_ref = logit(p_ref)
    u = u_ref
    traj = {}
    for t in range(steps + 1):
        if t in record:
            traj[t] = sig(u)
        g = 0.0
        for w, chosen, q in pairs:
            sgn = 1.0 if chosen == "b" else -1.0          # m = sgn*(u - u_ref)
            m = sgn * (u - u_ref)
            # d/du of soft-BCE DPO term
            g += w * beta * (sig(beta * m) - q) * sgn
            # DPOP penalty: active when log pi(chosen) < log pi_ref(chosen)
            logp_c = -np.logaddexp(0, -sgn * u)          # log sigmoid(sgn*u)
            logp_c_ref = -np.logaddexp(0, -sgn * u_ref)
            if logp_c_ref - logp_c > 0:
                # d/du [ -log sig(sgn*u) ] = -sgn * sig(-sgn*u)
                g += w * lam * (-sgn * sig(-sgn * u))
        u -= lr * g
        if not np.isfinite(u) or abs(u) > 60:            # diverged towards a hard rule
            traj["diverged_at"] = t
            break
    return sig(u), traj

if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    target = 0.90
    print("Population fixed points of DPO-Positive for a soft rule with real confidence 0.90")
    print("-" * 92)

    rows = []
    # 1) Naive: pair frequencies mirror the confidence (90% b>b', 10% b'>b), hard labels
    for p_ref in (0.70, 0.90):
        for beta in (0.1, 1.0):
            pairs = [(0.9, "b", 1.0), (0.1, "bp", 1.0)]
            pf, _ = run(p_ref, pairs, beta=beta)
            rows.append(("frequency-matched hard pairs (90/10)", p_ref, beta, pf))

    # 2) Naive rule enforcement: every pair prefers the consequent
    pf, tr = run(0.70, [(1.0, "b", 1.0)], beta=0.1)
    rows.append(("one-directional hard pairs (rule as hard)", 0.70, 0.1, pf))

    # 3) Proposed: residual soft label q = sigmoid(beta * (logit(target) - logit(p_ref)))
    for p_ref in (0.70, 0.90, 0.99):
        for beta in (0.1, 1.0):
            lam_tilt = logit(target) - logit(p_ref)      # how much log-odds must move
            q = sig(beta * abs(lam_tilt))
            chosen = "b" if lam_tilt >= 0 else "bp"      # orient chosen = value to increase
            pf, _ = run(p_ref, [(1.0, chosen, q)], beta=beta)
            rows.append((f"residual soft label q={q:.4f}", p_ref, beta, pf))

    print(f"{'pair construction':45s} {'pi_ref(b)':>9s} {'beta':>5s} {'converged pi(b)':>16s}")
    for name, p_ref, beta, pf in rows:
        print(f"{name:45s} {p_ref:9.2f} {beta:5.1f} {pf:16.6f}")

    # 4) Gap-driven hard pairs (direction only): crosses 0.90 but does not stop there
    rec = (0, 50, 100, 200, 400, 800, 1600, 3200, 6400, 12800)
    _, tr = run(0.70, [(1.0, "b", 1.0)], beta=0.1, lr=0.5, steps=12800, record=rec)
    print("\nGap-driven HARD pairs from pi_ref(b)=0.70 (target 0.90): pi(b) over training steps")
    print({k: round(v, 4) for k, v in tr.items() if k != "diverged_at"})

    # 5) What sampling temperature T=0.7 does to a perfectly calibrated conditional
    print("\nEffect of sampling temperature 0.7 on a calibrated binary conditional p:")
    for p in (0.6, 0.8, 0.9, 0.95):
        a, b = p ** (1 / 0.7), (1 - p) ** (1 / 0.7)
        print(f"  p={p:.2f} -> sampled frequency {a / (a + b):.3f}")
