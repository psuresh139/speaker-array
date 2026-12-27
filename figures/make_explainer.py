"""One picture of the whole problem: 256 start times -> arrows that add at each finger -> push in the air.

usage: python make_explainer.py OUTPUT_DIR      (needs numpy, matplotlib, ffmpeg; CPU only, about a minute)
"""
import os, subprocess, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
k = 2*np.pi*40e3/343.0; g = (np.arange(16) - 7.5)*0.0105
SPK = np.stack([*np.meshgrid(g, g, indexing="ij"), np.zeros((16, 16))], -1).reshape(-1, 3)
UNIT = (1/(4*np.pi*np.linalg.norm([0, 0, 0.15] - SPK, axis=-1))).sum()     # 1 = one perfect centred focus

def matrix(pos):
    r = np.linalg.norm(np.asarray(pos)[..., None, :] - SPK, axis=-1)
    return (np.exp(1j*k*r)/(4*np.pi*UNIT*r)).astype(np.complex64)
P = lambda z: z/np.maximum(np.abs(z), 1e-30)

def best_shared(A):
    "weighted Gerchberg-Saxton from several starts; keep the strongest weakest finger"
    rng = np.random.default_rng(0); best, bu = -1, None
    starts = [P(A[0].conj() + a*A[1].conj() + b*A[2].conj()) for a in (1, -1) for b in (1, -1)]
    starts += [np.exp(1j*rng.uniform(0, 2*np.pi, 256)) for _ in range(60)]
    for u in starts:
        w = np.ones(3)/3
        for _ in range(150):
            p = A @ u; w = w*np.abs(p).mean()/(np.abs(p) + 1e-12); w /= w.sum(); u = P(A.conj().T @ (w*P(p)))
            s = (np.abs(A @ u)**2).min()
            if s > best: best, bu = s, u
    return bu

Z = 0.15
HAND = np.array([[-0.026, -0.014, Z], [0.002, 0.024, Z], [0.028, -0.010, Z]])
SHIFT = np.array([0.006, -0.005, 0])
rand = np.exp(1j*np.random.default_rng(4).uniform(0, 2*np.pi, 256))
one = P(matrix(HAND)[0].conj()); three = best_shared(matrix(HAND)); again = best_shared(matrix(HAND + SHIFT))

# (seconds, pattern from, pattern to, hand from, hand to, caption)
S = [(2.0, rand, rand, 0, 0, "1. Random start times: the waves cancel. Nothing to feel."),
     (1.5, rand, one, 0, 0, "2. Choose each start time so the waves reach ONE finger in step..."),
     (2.0, one, one, 0, 0, "2. ...the 256 arrows line up end to end. One strong spot."),
     (1.5, one, three, 0, 0, "3. Three fingers must share the same 256 choices..."),
     (2.5, three, three, 0, 0, "3. ...so each gets a shorter, slightly bent chain. This is the best compromise."),
     (1.5, three, three, 0, 1, "4. The hand moves but the pattern does not: the arrows curl up."),
     (1.5, three, three, 1, 1, "4. Under a centimetre of movement, and the push is mostly gone."),
     (1.0, three, again, 1, 1, "5. Choose again for where the hand is now..."),
     (2.0, again, again, 1, 1, "5. ...and it is back. Doing this in time is the hard part.")]
FPS = 15
frames = []
for dur, u0, u1, h0, h1, cap in S:
    n = int(dur*FPS)
    for i in range(n):
        t = (i + 1)/n; t = t*t*(3 - 2*t)
        u = np.exp(1j*(np.angle(u0) + t*np.angle(u1*u0.conj())))
        frames.append((u, HAND + (h0 + (h1 - h0)*t)*SHIFT, cap))

INK, SOFT, COL = "#0b0b0b", "#52514e", ["#2a78d6", "#eb6834", "#1baf7a"]
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT,
                     "axes.edgecolor": "#c3c2b7", "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb"})
fig = plt.figure(figsize=(12.8, 5.6), dpi=100)
a1, a2, a3 = (fig.add_axes([x, 0.14, 0.27, 0.62]) for x in (0.04, 0.37, 0.70))
for ax, title, sub in [(a1, "What you choose", "256 speakers; colour = when each starts"),
                       (a2, "What adds up at each finger", "one arrow per speaker, end to end"),
                       (a3, "What you get", "darker = stronger push; circles = fingers")]:
    ax.set_title(title, fontsize=14, pad=22); ax.text(0.5, 1.025, sub, transform=ax.transAxes, ha="center", color=SOFT, fontsize=10.5)

im1 = a1.imshow(np.zeros((16, 16)), cmap="twilight", vmin=-np.pi, vmax=np.pi, origin="lower"); a1.set_xticks([]); a1.set_yticks([])
cax = fig.add_axes([0.085, 0.095, 0.18, 0.022]); cb = fig.colorbar(im1, cax=cax, orientation="horizontal", ticks=[-np.pi, 0, np.pi])
cb.ax.set_xticklabels(["0", "half a cycle", "full cycle"], fontsize=9); cb.outline.set_visible(False)

th = np.linspace(0, 2*np.pi, 200); a2.plot(np.cos(th), np.sin(th), color="#c3c2b7", lw=1, ls="--")
a2.text(0, -1.09, "dashed ring = one perfect focus", ha="center", color=SOFT, fontsize=9.5)
a2.set_xlim(-1.18, 1.18); a2.set_ylim(-1.18, 1.18); a2.set_aspect("equal"); a2.axis("off")
chains = [a2.plot([], [], color=c, lw=2)[0] for c in COL]; tips = [a2.plot([], [], "o", color=c, ms=8)[0] for c in COL]
a2.plot(0, 0, "+", color=INK, ms=10)
reads = [a2.text(x, 1.10, "", ha="center", fontsize=11) for x in (-0.75, 0.05, 0.85)]
for x, c in zip((-1.09, -0.29, 0.51), COL): a2.plot(x, 1.13, "o", color=c, ms=8, clip_on=False)

E = 0.06; xs = np.linspace(-E, E, 241); X, Y = np.meshgrid(xs, xs)
G = matrix(np.stack([X, Y, np.full_like(X, Z)], -1).reshape(-1, 3))
im3 = a3.imshow(np.zeros_like(X), cmap="Blues", vmin=0, vmax=0.45, origin="lower", extent=[-60, 60, -60, 60])
a3.set_xlabel("mm"); rings = [a3.plot([], [], "o", ms=17, mfc="none", mec=c, mew=2.5)[0] for c in COL]
caption = fig.text(0.5, 0.94, "", ha="center", fontsize=15)

def draw(u, hand, cap):
    A = matrix(hand)
    im1.set_data(np.angle(u).reshape(16, 16).T)
    for j in range(3):
        z = np.r_[0, np.cumsum(A[j]*u)]; chains[j].set_data(z.real, z.imag); tips[j].set_data([z[-1].real], [z[-1].imag])
        reads[j].set_text(f"push {abs(z[-1])**2:.2f}"); rings[j].set_data([1000*hand[j, 0]], [1000*hand[j, 1]])
    im3.set_data((np.abs(G @ u.astype(np.complex64))**2).reshape(X.shape)); caption.set_text(cap)

mp4 = f"{out}/explainer.mp4"
w = FFMpegWriter(fps=FPS, extra_args=["-pix_fmt", "yuv420p", "-crf", "20"])
with w.saving(fig, mp4, dpi=100):
    for f in frames: draw(*f); w.grab_frame()
draw(three, HAND, S[4][-1]); fig.savefig(f"{out}/explainer_still.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vf", "fps=10,scale=1000:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=none", f"{out}/explainer.gif"], check=True)
for name, u, h in [("one", one, HAND), ("three", three, HAND), ("moved", three, HAND + SHIFT), ("again", again, HAND + SHIFT)]:
    print(f"{name:6s}", np.round(np.abs(matrix(h) @ u)**2, 3))
