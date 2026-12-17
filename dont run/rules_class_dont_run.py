"""
Copy of rules_class.py with more complex strategies for the Par agents.
It is imported by agent_class_dont_run.py and not meant to be run by itself.
The same strategies are in the game (pubcrawl game/index.html, ParBrain), so
model and game can be compared.

Par: be inside every pub for 15 minutes. A pub only counts if we get in at
least 15 minutes before it closes ("deadline" below) and stay the 15 minutes.

FAIR INFORMATION: a Par agent knows exactly what a player of the game knows:
    - the pub card: opening hours, walking times, capacity, popularity,
      staying score,
    - the queue at a pub when it arrives there, and the game's estimate of
      that wait: (q + 1) * (MIN_STAYING_TIME + STAYING_RANGE * staying) / capacity,
    - its own place in a queue it stands in, and how long it has waited.
It does NOT see queues at other pubs, the other agents, or their numbers.
From the pub card it makes a rough starting guess of the queues
(build_public_prior). It learns during the night, like a player would:
    - how far off the game's wait estimate usually is (wait_factor),
    - the queues it has seen (they fade out over MEMORY_TAU minutes),
    - crowd_learner also learns how crowded the night and each pub are.

Every Par agent gets ONE strategy. A strategy is
    - a priority list of pub rules ("rule_..."): the first rule that does not
      return False decides where to walk. A rule returns [pub, queue_rule],
      the same format as in rules_class.py.
    - a queue rule ("queue_..."): join the queue we just arrived at or not
      (False = walk on; the pub is then "skipped" for a while).
    - a renege rule ("renege_..."): leave a queue we are standing in (the
      player's "Give up and leave").
Agents may also wait at the door of a pub that opens soon, like the player.

Strategies (STRATEGY_NAMES):
    sheet_route      Follow one of the routes that players finished in the
                     Par spreadsheet, skip long queues and come back to them
                     later (what most players did), but hurry to a pub when
                     it is about to be too late for it.
    deadline_first   Earliest deadline first: always go where the time left
                     is shortest, otherwise to the pub we get into soonest,
                     saving pubs that are open late for the end.
    rollout_planner  Looks ahead: for every possible next pub it plays the
                     rest of the night through in its head (greedy rollout
                     with expected walks and queues) and picks the next pub
                     that gives the most pubs, then the earliest finish.
                     Uses the same look-ahead to decide whether to queue.
                     This is "our agent" in the game.
    opening_rush     Be at the door when popular pubs open (Kajsabaren,
                     Hubben, Café Bulten/Järnvägsvagnen, one of the 19:00
                     pubs). Fills the gaps with short visits to pubs nearby,
                     then continues as deadline_first.
    crowd_learner    Learns from every queue it sees how crowded the night
                     is and which pubs are busier than their card suggests,
                     and avoids them: goes where walk + learned wait is
                     smallest, saving pubs open late for last.
    cluster_sweep    Splits the pubs into groups of pubs that are close to
                     each other (found from walktimes.csv) and finishes one
                     group before walking to the next, choosing the next
                     group by distance and urgency.
"""
import math
import random

import numpy as np

DRINK_TIME = 15           # Par: 15 minutes inside each pub
MIN_STAYING_TIME = 15     # the game's (and General_agent's) wait estimate
STAYING_RANGE = 100
# Starting guess of the queues, from the pub card only. These are a player's
# assumptions, not numbers taken from the model's agents.
ASSUMED_CROWD = 230       # groups of 5 out at the busiest time (about 1,150 students)
POP_SENSITIVITY = 4.0     # how strongly popularity attracts people
SHARE_INSIDE = 0.8        # share of the crowd inside a pub (the rest walk or queue)
QUEUE_FRACTION = 0.4      # share of the overflow that queues (the rest go elsewhere)
RAMP_MINUTES = 20         # a queue builds up over this long after opening
MEMORY_TAU = 40           # minutes until a queue we saw is mostly forgotten
MAX_DOOR_WAIT = 20        # longest we wait outside a pub that is not open yet
DOOR_LATE = 8             # opening_rush: still counts as "at the door" this late
ROLLOUT_WIDTH = 8         # rollout_planner: next pubs that are looked at in depth
RENEGE_CHECK = 3          # minutes between checks whether to leave a queue

STRATEGY_NAMES = ["sheet_route", "deadline_first", "rollout_planner",
                  "opening_rush", "crowd_learner", "cluster_sweep"]

# Pub order of the players who finished Par in the spreadsheet (the order in
# which they got in, without the queues they skipped), plus rule_order_5.
SHEET_ROUTES = {
    "Hanna":   [3, 14, 17, 16, 4, 8, 2, 9, 15, 12, 6, 13, 5, 18, 10, 11, 7, 1, 0],
    "Lila":    [3, 14, 16, 6, 2, 17, 18, 11, 10, 12, 13, 5, 8, 15, 4, 7, 9, 0, 1],
    "Elsa":    [3, 17, 16, 14, 4, 5, 8, 2, 13, 15, 12, 18, 11, 6, 10, 7, 1, 0, 9],
    "Hugo":    [3, 14, 12, 17, 13, 8, 5, 16, 15, 9, 2, 4, 7, 18, 6, 10, 11, 1, 0],
    "Test":    [3, 17, 14, 2, 16, 13, 8, 5, 4, 15, 12, 10, 6, 7, 11, 18, 1, 0, 9],
    "Opening": [6, 7, 18, 16, 11, 10, 3, 2, 14, 4, 5, 8, 17, 13, 12, 15, 9, 0, 1],
}


def assumed_crowd(t):
    """How many groups a player would guess are out at minute t: people
    arrive during the first 1.5 hours and go home from 23:00."""
    if t < 90:
        share = t / 90
    elif t < 360:
        share = 1.0
    else:
        share = max(0.25, 1.0 - 0.75 * (t - 360) / 240)
    return ASSUMED_CROWD * share


def build_public_prior(pubs, finish_time):
    """
    Starting guess of the queue (in groups) at every pub and minute, using
    only the pub cards: the assumed crowd spreads over the open pubs by
    popularity and staying score; what does not fit queues. A queue cannot
    shrink faster than the pub lets people in.
    Returns (prior[t][pub], unit[pub]) where unit is the game's estimated
    minutes of waiting per group ahead of you.
    """
    n = len(pubs)
    T = finish_time + 1
    popularity = np.array([p.popularity for p in pubs], dtype=float)
    staying = np.array([p.staying_score for p in pubs], dtype=float)
    capacity = np.array([p.capacity for p in pubs], dtype=float)
    open_t = np.array([p.opening_time for p in pubs])
    close_t = np.array([p.closing_time for p in pubs])
    unit = (MIN_STAYING_TIME + STAYING_RANGE * staying) / capacity

    times = np.arange(T)
    crowd = np.array([assumed_crowd(t) for t in times])
    weight = np.exp(POP_SENSITIVITY * popularity) * (0.5 + staying)
    is_open = (open_t[None, :] <= times[:, None]) & (times[:, None] < close_t[None, :])
    w = is_open * weight[None, :]
    total = np.maximum(w.sum(axis=1, keepdims=True), 1e-9)
    demand = crowd[:, None] * SHARE_INSIDE * w / total
    queue = np.maximum(0.0, demand - capacity[None, :]) * QUEUE_FRACTION
    queue *= np.clip((times[:, None] - open_t[None, :]) / RAMP_MINUTES, 0.0, 1.0)
    for t in range(1, T):
        queue[t] = np.where(is_open[t], np.maximum(queue[t], queue[t - 1] - 1 / unit), 0.0)
    return queue.tolist(), unit.tolist()


def auto_clusters(walk, threshold=2):
    """Groups of pubs where every pub is within `threshold` minutes of another
    pub in the group (single linkage on walktimes.csv)."""
    n = len(walk)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a in range(n):
        for b in range(a + 1, n):
            if min(walk[a][b], walk[b][a]) <= threshold:
                parent[find(a)] = find(b)
    groups = {}
    for a in range(n):
        groups.setdefault(find(a), []).append(a)
    return list(groups.values())


class Rules():
    '''The class defines a set of rules and the priority order in which they are followed. The naming of rules shall follow the format "rule_" + "name of rule".'''
    def __init__(self, actions, max_rules):
        '''Initializes the class with a list of actions and a maximum number of rules.'''
        self.available_actions = actions
        self.priority_list = []
        self.max_rules = max_rules

    def get_rules(self):
        '''Finds methods starting with 'rule_' in the class and returns their names in a list.'''
        class_type = type(self)
        return [method for method in dir(class_type) if callable(getattr(class_type, method)) and method.startswith('rule_')]

    # ------------------------------------------------------------------ #
    # Set-up                                                              #
    # ------------------------------------------------------------------ #
    def setup_strategy(self, strategy, pubs, finish_time=600, prior=None):
        """Store the pub cards, the starting guess of the queues, and pick the
        strategy, rules, queue rule, renege rule, start pub and personal
        parameters. prior = build_public_prior(pubs, finish_time), passed in so
        it is only computed once per night."""
        self.n_pubs = len(pubs)
        self.W = np.asarray(pubs[0].walktimes).astype(int).tolist()
        self.open_t = [int(p.opening_time) for p in pubs]
        self.close_t = [int(p.closing_time) for p in pubs]
        self.deadline = [c - DRINK_TIME for c in self.close_t]
        self.prior, self.unit = prior if prior is not None else build_public_prior(pubs, finish_time)
        self.T = len(self.prior) - 1

        self.skipped = {}      # pub id -> minute we last walked away from its queue
        self.target = None     # pub id we are walking to / waiting at
        self.last_renege_check = -RENEGE_CHECK
        self.wait_factor = 1.0                  # learned: real wait / the game's estimate
        self.crowd_scale = 1.0                  # crowd_learner: how crowded the night is vs the guess
        self.pub_bias = [0.0] * self.n_pubs     # crowd_learner: extra groups queueing at each pub vs the guess
        self.learns_crowd = False

        # personal parameters, so agents with the same strategy still differ
        self.patience = random.uniform(10, 35)        # minutes of queue we accept
        self.skip_cooldown = random.uniform(30, 60)   # minutes before returning to a skipped pub
        self.urgency_margin = random.uniform(15, 30)  # spare minutes that count as "hurry"
        self.save_weight = random.uniform(2, 6)       # how much late-open pubs are saved for last
        self.save_gamma = random.uniform(0.05, 0.3)   # same, inside the rollouts
        self.loyalty = random.uniform(5, 15)          # minutes a queue may be worse than walking on

        if strategy is None:
            strategy = random.choice(STRATEGY_NAMES)
        if strategy not in STRATEGY_NAMES:
            raise ValueError(f"Unknown Par strategy {strategy}, choose from {STRATEGY_NAMES}")
        self.strategy_name = strategy

        if strategy == "sheet_route":
            self.route_name, self.route = random.choice(list(SHEET_ROUTES.items()))
            self.rules = [self.rule_urgent, self.rule_follow_route]
            self.queue_rule, self.renege_rule = self.queue_patience, self.renege_patience
            self.start_pub = self.route[0]
        elif strategy == "deadline_first":
            self.rules = [self.rule_urgent, self.rule_deadline_first]
            self.queue_rule, self.renege_rule = self.queue_patience, self.renege_patience
            self.start_pub = 3
        elif strategy == "rollout_planner":
            self.rules = [self.rule_rollout_planner]
            self.queue_rule, self.renege_rule = self.queue_rollout, self.renege_urgent
            self.start_pub = self.best_start_by_rollout()
        elif strategy == "opening_rush":
            self.door_plan = self.make_door_plan(pubs)
            self.rules = [self.rule_urgent, self.rule_opening_rush, self.rule_deadline_first]
            self.queue_rule, self.renege_rule = self.queue_patience, self.renege_patience
            self.start_pub = 16
        elif strategy == "crowd_learner":
            self.learns_crowd = True
            self.rules = [self.rule_urgent, self.rule_crowd_learner]
            self.queue_rule, self.renege_rule = self.queue_learned, self.renege_urgent
            self.start_pub = 3
        elif strategy == "cluster_sweep":
            self.clusters = auto_clusters(self.W)
            self.cluster_of = {j: c for c, group in enumerate(self.clusters) for j in group}
            self.rules = [self.rule_urgent, self.rule_cluster_sweep]
            self.queue_rule, self.renege_rule = self.queue_patience, self.renege_patience
            self.start_pub = 3
        return self.start_pub

    def make_door_plan(self, pubs):
        """One popular, small pub per opening time after 17:00, to be first at its door."""
        by_open = {}
        for p in pubs:
            if p.opening_time > 0 and p.popularity >= 0.6 and p.capacity < 40:
                by_open.setdefault(p.opening_time, []).append(p)
        plan = []
        for opening in sorted(by_open):
            group = by_open[opening]
            weights = [p.popularity / p.capacity for p in group]
            plan.append(random.choices(group, weights=weights)[0].get_index())
        return plan

    # ------------------------------------------------------------------ #
    # Beliefs and learning                                                #
    # ------------------------------------------------------------------ #
    def observe_queue(self, pub, queue_length, t):
        """We arrived at a pub and saw its queue (also 0 when there is none)."""
        j, t = pub.get_index(), min(max(int(t), 0), self.T)
        if self.learns_crowd and t >= self.open_t[j]:
            guess = self.prior[t][j]
            if guess >= 1:   # a pub we expected to be busy tells us how busy the night is
                r = min(3.0, max(0.3, queue_length / guess))
                self.crowd_scale = 0.75 * self.crowd_scale + 0.25 * r
            self.pub_bias[j] = 0.5 * self.pub_bias[j] + 0.5 * (queue_length - guess * self.crowd_scale)
        self.queues[j] = [t, int(queue_length)]

    def observe_wait(self, pub, groups_ahead, waited):
        """We got in after `waited` minutes with `groups_ahead` groups ahead of
        us: learn how far off the game's estimate is."""
        if groups_ahead < 1:
            return
        estimate = (groups_ahead + 1) * self.unit[pub.get_index()]
        ratio = min(5.0, max(0.2, waited / estimate))
        self.wait_factor = math.exp(0.7 * math.log(self.wait_factor) + 0.3 * math.log(ratio))

    def guessed_queue(self, j, t):
        """Starting guess at pub j, minute t (crowd_learner scales it with what it learned)."""
        q = self.prior[t][j]
        if self.learns_crowd:
            q = max(0.0, q * self.crowd_scale + self.pub_bias[j])
        return q

    def predicted_queue(self, j, t):
        """Queue we expect at pub j at minute t: the guess, corrected by the
        last queue we saw there (the correction fades with time)."""
        t = min(max(int(t), 0), self.T)
        q = self.guessed_queue(j, t)
        seen_t, seen_q = self.queues[j]
        if seen_q >= 0 and seen_t <= t:
            q += (seen_q - self.guessed_queue(j, seen_t)) * math.exp(-(t - seen_t) / MEMORY_TAU)
        return max(0.0, q)

    def wait_for(self, j, queue_length):
        """Minutes to get through a queue of queue_length groups at pub j:
        the game's estimate (q + 1) * unit, times what we learned about it."""
        q = queue_length + min(queue_length, 1.0)
        return q * self.unit[j] * self.wait_factor

    def expected_entry(self, pos, t, j):
        """Minute we expect to get into pub j when we leave pub pos at minute t."""
        ready = max(t + self.W[pos][j], self.open_t[j])
        return ready + self.wait_for(j, self.predicted_queue(j, ready))

    def unvisited(self):
        return [j for j in range(self.n_pubs) if not self.visited_pubs[j]]

    def pos_id(self):
        return self.position.get_index()

    def cooling_down(self, j, t):
        return j in self.skipped and t - self.skipped[j] < self.skip_cooldown

    def spare_time(self, pos, t, j):
        """Minutes left before pub j's deadline if we go there now (negative = too late)."""
        return self.deadline[j] - self.expected_entry(pos, t, j)

    def opens_soon(self, pos, t, j):
        """True if pub j is open when we get there, or opens shortly after."""
        return self.open_t[j] - (t + self.W[pos][j]) <= MAX_DOOR_WAIT

    def go(self, pubs, j, queue_rule=None):
        self.target = j
        return [pubs[j], queue_rule or self.queue_rule]

    def wait_at_door(self, pub, t):
        """We arrived before the pub opens: wait outside if it opens soon."""
        j = pub.get_index()
        return 0 < self.open_t[j] - t <= MAX_DOOR_WAIT and self.open_t[j] <= self.deadline[j]

    # ------------------------------------------------------------------ #
    # Look-ahead                                                          #
    # ------------------------------------------------------------------ #
    def rollout(self, pos, t, remaining, first=None, first_entry=None):
        """
        Play the rest of the night through with expected walks and queues.
        Optionally start with pub `first` (got into at `first_entry`). After
        that it greedily goes to the pub with the smallest
            entry time + save_gamma * spare time
        so pubs with little time left go first. Returns (pubs done, finish).
        """
        remaining = set(remaining)
        done = 0
        if first is not None:
            entry = self.expected_entry(pos, t, first) if first_entry is None else first_entry
            if entry > self.deadline[first]:
                return (-1, math.inf)
            remaining.discard(first)
            done, pos, t = 1, first, entry + DRINK_TIME
        while remaining:
            best, best_cost, best_entry = None, math.inf, None
            for j in sorted(remaining):
                entry = self.expected_entry(pos, t, j)
                if entry > self.deadline[j]:
                    continue
                cost = entry + self.save_gamma * (self.deadline[j] - entry)
                if cost < best_cost:
                    best, best_cost, best_entry = j, cost, entry
            if best is None:
                break
            remaining.discard(best)
            done, pos, t = done + 1, best, best_entry + DRINK_TIME
        return (done, t)

    def rollout_value(self, pos, t, remaining, first, first_entry=None):
        done, finish = self.rollout(pos, t, remaining, first, first_entry)
        return (done, -finish)

    def best_start_by_rollout(self):
        """Start pub (one that is open at 17:00) with the best rolled-out night."""
        everything = list(range(self.n_pubs))
        starts = [j for j in everything if self.open_t[j] == 0]
        return max(starts, key=lambda s: self.rollout_value(s, 0, everything, s, 0))

    # ------------------------------------------------------------------ #
    # Pub rules (return [pub, queue_rule] or False)                       #
    # Called as rule(agent, pubs, t); agent is self.                      #
    # ------------------------------------------------------------------ #
    def rule_urgent(self, agent, pubs, t):
        """Go to the pub with the least spare time if that is below our margin."""
        pos = self.pos_id()
        best = None
        for j in self.unvisited():
            spare = self.spare_time(pos, t, j)
            if 0 <= spare <= self.urgency_margin and (best is None or spare < best[0]):
                best = (spare, j)
        if best is None:
            return False
        return self.go(pubs, best[1], self.queue_if_in_time)

    def rule_follow_route(self, agent, pubs, t):
        """Next pub of our spreadsheet route that we can still make, is open
        (or opens soon) and was not skipped recently."""
        pos = self.pos_id()
        for j in self.route:
            if self.visited_pubs[j] or self.spare_time(pos, t, j) < 0:
                continue
            if self.cooling_down(j, t) or not self.opens_soon(pos, t, j):
                continue
            return self.go(pubs, j)
        # everything left was skipped a moment ago: return to the best of them
        options = [j for j in self.unvisited() if self.spare_time(pos, t, j) >= 0 and self.opens_soon(pos, t, j)]
        if not options:
            return False
        return self.go(pubs, min(options, key=lambda j: self.expected_entry(pos, t, j)))

    def rule_deadline_first(self, agent, pubs, t):
        """Least spare time first when it is getting tight, otherwise the pub
        we get into soonest, with a penalty for pubs that are open long."""
        pos = self.pos_id()
        options = []
        for j in self.unvisited():
            entry = self.expected_entry(pos, t, j)
            spare = self.deadline[j] - entry
            if spare < 0 or self.cooling_down(j, t) or not self.opens_soon(pos, t, j):
                continue
            options.append((j, entry, spare))
        if not options:
            return False
        tight = [o for o in options if o[2] <= 2 * self.urgency_margin]
        if tight:
            return self.go(pubs, min(tight, key=lambda o: o[2])[0])
        best = min(options, key=lambda o: (o[1] - t) + self.save_weight * min(o[2], 240) / 60)
        return self.go(pubs, best[0])

    def rule_rollout_planner(self, agent, pubs, t):
        """Next pub that gives the best rolled-out night (most pubs, then earliest finish)."""
        pos = self.pos_id()
        remaining = self.unvisited()
        options = []
        for j in remaining:
            entry = self.expected_entry(pos, t, j)
            if entry <= self.deadline[j]:
                options.append((entry, self.deadline[j] - entry, j))
        if not options:
            return False
        soonest = sorted(options)[:ROLLOUT_WIDTH]
        tightest = sorted(options, key=lambda o: (o[1], o[2]))[:2]
        candidates = sorted({o[2] for o in soonest + tightest})
        best = max(candidates, key=lambda j: (self.rollout_value(pos, t, remaining, j), -self.expected_entry(pos, t, j)))
        return self.go(pubs, best)

    def rule_opening_rush(self, agent, pubs, t):
        """Be at the door of the next pub in our door plan when it opens; fill
        the time before with a nearby pub if there is time for one."""
        pos = self.pos_id()
        for j in self.door_plan:
            if self.visited_pubs[j] or t > self.open_t[j] + DOOR_LATE:
                continue
            if t + self.W[pos][j] >= self.open_t[j] - 2:
                return self.go(pubs, j)
            best, best_entry = None, math.inf
            for k in self.unvisited():
                if k in self.door_plan:
                    continue
                entry = self.expected_entry(pos, t, k)
                if entry > self.deadline[k]:
                    continue
                if entry + DRINK_TIME + self.W[k][j] <= self.open_t[j] + 2 and entry < best_entry:
                    best, best_entry = k, entry
            return self.go(pubs, j if best is None else best)
        return False

    def rule_crowd_learner(self, agent, pubs, t):
        """Least spare time first when it is getting tight, otherwise the
        smallest walk + learned wait, saving pubs open late for last."""
        pos = self.pos_id()
        best, best_cost, tight, tight_spare = None, math.inf, None, math.inf
        for j in self.unvisited():
            entry = self.expected_entry(pos, t, j)
            spare = self.deadline[j] - entry
            if spare < 0 or self.cooling_down(j, t) or not self.opens_soon(pos, t, j):
                continue
            if spare <= 2 * self.urgency_margin and spare < tight_spare:
                tight, tight_spare = j, spare
            cost = (entry - t) + self.save_weight * min(spare, 240) / 60
            if cost < best_cost:
                best, best_cost = j, cost
        if tight is not None:
            return self.go(pubs, tight)
        if best is None:
            return False
        return self.go(pubs, best)

    def rule_cluster_sweep(self, agent, pubs, t):
        """Finish the group of nearby pubs we are in, then move to the group
        that is closest and most urgent."""
        pos = self.pos_id()

        def options(group):
            out = []
            for j in group:
                if self.visited_pubs[j] or self.cooling_down(j, t) or not self.opens_soon(pos, t, j):
                    continue
                entry = self.expected_entry(pos, t, j)
                if entry <= self.deadline[j]:
                    out.append((entry, j))
            return out

        here = options(self.clusters[self.cluster_of[pos]])
        if here:
            return self.go(pubs, min(here)[1])
        best, best_cost = None, math.inf
        for group in self.clusters:
            opts = options(group)
            if not opts:
                continue
            first_entry, first = min(opts)
            earliest_deadline = min(self.deadline[j] for j in group if not self.visited_pubs[j])
            cost = (first_entry - t) + self.save_weight * (earliest_deadline - t) / 60 - 3 * len(opts)
            if cost < best_cost:
                best, best_cost = first, cost
        if best is None:
            return False
        return self.go(pubs, best)

    def fallback_choice(self, pubs, t):
        """Nothing fits our strategy: try any unvisited pub that we could still
        make if its queue is short (even if Par is lost, more pubs is better).
        Only give up when even walking straight in would be too late."""
        pos = self.pos_id()
        options = [j for j in self.unvisited() if max(t + self.W[pos][j], self.open_t[j]) <= self.deadline[j]]
        if not options:
            return False
        return self.go(pubs, min(options, key=lambda j: self.expected_entry(pos, t, j)), self.queue_if_in_time)

    # ------------------------------------------------------------------ #
    # Queue rules: called as queue_rule(agent, pub, queue_length, t)      #
    # True = join the queue.                                              #
    # ------------------------------------------------------------------ #
    def queue_always(self, agent, pub, queue_length, time_step):
        return True

    def queue_if_in_time(self, agent, pub, queue_length, time_step):
        """Join if we get in before the deadline (otherwise it cannot count)."""
        j = pub.get_index()
        return time_step + self.wait_for(j, queue_length) <= self.deadline[j]

    def last_chance(self, j, t, wait):
        """Skipping now leaves too little time to come back later."""
        return self.deadline[j] - (t + wait) < self.skip_cooldown

    def has_alternative(self, j, t):
        for k in self.unvisited():
            if k == j or self.cooling_down(k, t) or not self.opens_soon(j, t, k):
                continue
            if self.spare_time(j, t, k) >= 0:
                return True
        return False

    def queue_patience(self, agent, pub, queue_length, time_step):
        """Join if the queue is within our patience, or if this is the last
        chance for this pub, or if there is nothing else to do."""
        j = pub.get_index()
        wait = self.wait_for(j, queue_length)
        if time_step + wait > self.deadline[j]:
            return False
        if wait <= self.patience or self.last_chance(j, time_step, wait):
            return True
        return not self.has_alternative(j, time_step)

    def queue_rollout(self, agent, pub, queue_length, time_step):
        """Join if the rolled-out night is at least as good as with the best
        other next pub (by a 10 minute margin on the finish time)."""
        j = pub.get_index()
        wait = self.wait_for(j, queue_length)
        if time_step + wait > self.deadline[j]:
            return False
        if wait <= 3:
            return True
        remaining = self.unvisited()
        join = self.rollout_value(j, time_step, remaining, j, time_step + wait)
        others = sorted((self.expected_entry(j, time_step, k), k) for k in remaining if k != j)
        for _, k in others[:ROLLOUT_WIDTH // 2]:
            done, neg_finish = self.rollout_value(j, time_step, remaining, k)
            if done > join[0] or (done == join[0] and -neg_finish < -join[1] - 10):
                return False
        return True

    def queue_learned(self, agent, pub, queue_length, time_step):
        """Join unless another pub is clearly quicker, by what we have learned."""
        j = pub.get_index()
        wait = self.wait_for(j, queue_length)
        if time_step + wait > self.deadline[j]:
            return False
        if wait <= self.patience or self.last_chance(j, time_step, wait):
            return True
        best_alt = math.inf
        for k in self.unvisited():
            if k == j or not self.opens_soon(j, time_step, k):
                continue
            entry = self.expected_entry(j, time_step, k)
            if entry <= self.deadline[k]:
                best_alt = min(best_alt, entry - time_step)
        return wait <= best_alt + self.loyalty

    # ------------------------------------------------------------------ #
    # Renege rules: called as renege_rule(agent, pub, place, t)           #
    # place = number of groups ahead of us. True = leave the queue.       #
    # ------------------------------------------------------------------ #
    def renege_urgent(self, agent, pub, place, t):
        """Leave if we can no longer make it here, or if another pub that
        closes earlier needs us to leave now."""
        j = pub.get_index()
        left = max(self.open_t[j] - t, 0) + self.wait_for(j, place)
        if t + left > self.deadline[j]:
            return True
        for k in self.unvisited():
            if k == j or self.deadline[k] >= self.deadline[j]:
                continue
            spare_k = self.spare_time(j, t, k)
            if 0 <= spare_k <= 5 and spare_k < self.deadline[j] - (t + left) - DRINK_TIME:
                return True
        return False

    def renege_patience(self, agent, pub, place, t):
        """renege_urgent, or we have waited much longer than our patience and
        there is still a long way to go (and we can come back later)."""
        if self.renege_urgent(agent, pub, place, t):
            return True
        j = pub.get_index()
        waited = t - max(getattr(self, "queue_start", t), self.open_t[j])
        left = self.wait_for(j, place)
        return (waited > 1.5 * self.patience and left > self.patience / 2
                and not self.last_chance(j, t, left) and self.has_alternative(j, t))
