"""
Movie of one pub-crawl night.

Self-contained: it runs the model step by step from the outside and does not
change pubcrawl_model.py. Delete this file to remove the movie entirely.

Run:   python pubcrawl_movie.py
Saves: pubcrawl_movie.mp4 if ffmpeg is installed, otherwise pubcrawl_movie.gif

What you see:
  - Each pub is a circle (size ~ capacity), placed so that walking times
    between pubs roughly match distances on the map (MDS on walktimes.csv).
    Circle colour = how full it is; grey = closed.
  - Dots are students:  dark blue = inside a pub,  orange = queueing (a line
    sticking out of the pub),  light blue = walking,  grey = outside, deciding.
  - Bottom strip: how many students are in each state over the night.
"""
import random

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import animation
from matplotlib.patches import Circle

import pubcrawl_model as pm

STATE_COLORS = {1: "#c8c8c8", 2: "#0F9ED5", 3: "#E97132", 4: "#156082"}  # same as the graphs
STATE_NAMES = {1: "outside, deciding", 2: "walking", 3: "in queue", 4: "inside"}


def pub_layout(walktimes, capacities, seed=0):
    """2D positions for the pubs from the walking-time matrix (classical MDS),
    then pushed apart a bit so circles of nearby pubs do not overlap."""
    D = (walktimes + walktimes.T) / 2.0
    n = len(D)
    J = np.eye(n) - np.ones((n, n)) / n
    B = -0.5 * J @ (D ** 2) @ J
    vals, vecs = np.linalg.eigh(B)
    top = np.argsort(vals)[::-1][:2]
    xy = vecs[:, top] * np.sqrt(np.maximum(vals[top], 0))

    radius = 0.35 * np.sqrt(capacities)
    gen = np.random.default_rng(seed)
    for _ in range(500):  # simple relaxation: push overlapping pubs apart
        moved = False
        for i in range(n):
            for j in range(i + 1, n):
                diff = xy[j] - xy[i]
                dist = np.linalg.norm(diff)
                need = radius[i] + radius[j] + 3.0  # room for labels and queues
                if dist < need:
                    direction = diff / dist if dist > 1e-9 else gen.normal(size=2)
                    direction /= np.linalg.norm(direction)
                    push = (need - dist) / 2
                    xy[i] -= direction * push
                    xy[j] += direction * push
                    moved = True
        if not moved:
            break
    return xy, radius


def record_night(seed=42, finish_time=600):
    print("Record started")
    """Run the model one minute at a time and record where every agent is."""
    random.seed(seed)
    rng = np.random.default_rng(seed)
    model = pm.Model(1, finish_time, pm.NUM_AGENTS, pm.sections, pm.agent_types,
                     pm.walktimes, pm.pubs, rng)
    # Model.run() normally creates these before stepping; step() appends to them.
    model.track_state, model.track_pub = [], []
    model.state_log = np.zeros((finish_time, len(model.agents)), dtype=int)
    model.pub_log = np.full((finish_time, len(model.agents)), -1)
    model.waits = []
    model.waits = []
    model.state_log = np.zeros((model.finish_time, len(model.agents)), dtype=int)
    model.pub_log = np.full((model.finish_time, len(model.agents)), -1)
    model.agents_in_pubs = {p.get_name(): {"queueing": [], "inside": [], "walking_towards": []}
                            for p in model.pubs}

    agents, pubs = model.agents, model.pubs
    capacities = np.array([p.get_capacity() for p in pubs], dtype=float)
    pub_xy, radius = pub_layout(pm.walktimes.astype(float), capacities)
    centre = pub_xy.mean(axis=0)

    n_agents, n_pubs = len(agents), len(pubs)
    # Fixed per-agent spot inside a pub (uniform in unit disk) and outside it.
    gen = np.random.default_rng(seed)
    ang = gen.uniform(0, 2 * np.pi, n_agents)
    rad = np.sqrt(gen.uniform(0, 1, n_agents))
    inside_offset = np.c_[np.cos(ang), np.sin(ang)] * rad[:, None] * 0.85
    outside_angle = gen.uniform(0, 2 * np.pi, n_agents)

    xy = np.full((finish_time, n_agents, 2), np.nan)
    state = np.zeros((finish_time, n_agents), dtype=int)
    n_inside = np.zeros((finish_time, n_pubs), dtype=int)
    n_queue = np.zeros((finish_time, n_pubs), dtype=int)
    is_open = np.zeros((finish_time, n_pubs), dtype=bool)

    walk_from = [None] * n_agents
    walk_start = np.zeros(n_agents)
    prev_state = np.zeros(n_agents, dtype=int)

    while model.time < finish_time:
        t = model.time
        print(f"t: {t}")
        position_before = [a.position for a in agents]
        model.step(rng)

        for p in pubs:
            k = p.get_index()
            n_inside[t, k] = len(p.agents_inside)
            n_queue[t, k] = len(p.queue)
            is_open[t, k] = p.is_open

        for i, a in enumerate(agents):
            s = a.state
            state[t, i] = s
            if s == 2 and prev_state[i] != 2:          # just started walking
                walk_from[i] = position_before[i]
                walk_start[i] = t
            prev_state[i] = s
            if s == 0:
                continue
            k = a.position.get_index()
            if s == 4:
                xy[t, i] = pub_xy[k] + inside_offset[i] * radius[k]
            elif s == 3:
                place = a.position.queue.index(a)
                out = pub_xy[k] - centre
                out = out / (np.linalg.norm(out) + 1e-9)
                side = np.array([-out[1], out[0]])
                row, col = divmod(place, 3)              # queue 3 wide
                xy[t, i] = pub_xy[k] + out * (radius[k] + 0.4 + 0.35 * row) + side * 0.3 * (col - 1)
            elif s == 2:
                start = pub_xy[walk_from[i].get_index()]
                end = pub_xy[k]
                duration = max(a.arrival_time - walk_start[i], 1)
                frac = np.clip((t - walk_start[i]) / duration, 0, 1)
                xy[t, i] = start + frac * (end - start)
            else:  # s == 1, standing outside the last pub
                d = radius[k] + 0.6
                xy[t, i] = pub_xy[k] + d * np.array([np.cos(outside_angle[i]), np.sin(outside_angle[i])])

        model.time += 1  # Model.run() normally does this

    names = [p.get_name() for p in pubs]
    return dict(xy=xy, state=state, n_inside=n_inside, n_queue=n_queue, is_open=is_open,
                pub_xy=pub_xy, radius=radius, capacity=capacities, names=names)


def make_movie(rec, filename="pubcrawl_movie", every=2, fps=15, dpi=90):
    """Animate a recording from record_night(). every = minutes per frame."""
    xy, state = rec["xy"], rec["state"]
    pub_xy, radius, cap = rec["pub_xy"], rec["radius"], rec["capacity"]
    T = len(state)

    fig = plt.figure(figsize=(12, 9))
    ax = fig.add_axes([0.03, 0.25, 0.94, 0.70])
    ax_t = fig.add_axes([0.07, 0.05, 0.86, 0.15])
    ax.set_aspect("equal")
    ax.axis("off")
    pad = radius.max() + 4
    ax.set_xlim(pub_xy[:, 0].min() - pad, pub_xy[:, 0].max() + pad)
    ax.set_ylim(pub_xy[:, 1].min() - pad, pub_xy[:, 1].max() + pad)

    cmap = plt.get_cmap("Oranges")  # matches the orange "how full" graph
    circles, labels = [], []
    for k, name in enumerate(rec["names"]):
        c = Circle(pub_xy[k], radius[k], ec="black", lw=1, zorder=1)
        ax.add_patch(c)
        circles.append(c)
        labels.append(ax.text(pub_xy[k, 0], pub_xy[k, 1] - radius[k] - 0.3, "",
                              ha="center", va="top", fontsize=7, zorder=4))

    dots = ax.scatter([], [], s=7, zorder=3)
    title = ax.set_title("", fontsize=14)
    for s, col in STATE_COLORS.items():
        ax.scatter([], [], c=col, s=25, label=STATE_NAMES[s])
    ax.legend(loc="upper left", fontsize=9, frameon=False)

    # Bottom strip: number of students in each state over the night
    counts = np.stack([(state == s).sum(axis=1) for s in (4, 3, 2, 1)])
    ax_t.stackplot(np.arange(T), counts, colors=[STATE_COLORS[s] for s in (4, 3, 2, 1)])
    hours = np.arange(0, T + 1, 60)
    ax_t.set_xticks(hours, [f"{(17 + h // 60) % 24:02d}:00" for h in hours])
    ax_t.set_xlim(0, T - 1)
    ax_t.set_ylabel("students")
    cursor = ax_t.axvline(0, color="black", lw=1.5)

    def draw(t):
        for k, c in enumerate(circles):
            inside, queue = rec["n_inside"][t, k], rec["n_queue"][t, k]
            if rec["is_open"][t, k]:
                c.set_facecolor(cmap(0.1 + 0.8 * inside / cap[k]))
                c.set_alpha(0.6)
                q = f"  queue {queue}" if queue else ""
                labels[k].set_text(f"{rec['names'][k]}\n{inside}/{int(cap[k])}{q}")
            else:
                c.set_facecolor("#dddddd")
                c.set_alpha(0.4)
                labels[k].set_text(f"{rec['names'][k]}\n(closed)")
        visible = state[t] > 0
        dots.set_offsets(xy[t, visible])
        dots.set_color([STATE_COLORS[s] for s in state[t, visible]])
        clock = 17 * 60 + t
        title.set_text(f"{(clock // 60) % 24:02d}:{clock % 60:02d}   "
                       f"({visible.sum()} students out)")
        cursor.set_xdata([t, t])
        return [dots, title, cursor, *circles, *labels]

    anim = animation.FuncAnimation(fig, draw, frames=range(0, T, every),
                                   interval=1000 / fps, blit=False)
    if animation.writers.is_available("ffmpeg"):
        out = filename + ".mp4"
        anim.save(out, writer="ffmpeg", fps=fps, dpi=dpi)
    else:
        out = filename + ".gif"
        anim.save(out, writer="pillow", fps=fps, dpi=dpi)
    plt.close(fig)
    print(f"saved {out}")
    return out


if __name__ == "__main__":
    make_movie(record_night(seed=42))
