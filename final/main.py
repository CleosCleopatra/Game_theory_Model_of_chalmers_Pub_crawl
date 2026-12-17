import numpy as np
from Old.optimal_agent import *
import random
import matplotlib.pyplot as plt
from model_class import *


# Definitions of indeces, based on the state variable in Agent class:

states_lst = ["not arrived","without pub","walking","in queue","in pub"]



agent_types = {"First timers": {"pop_average": 6, "pop_std": 1, "own_average": 13, "own_std": 5, "d_average": 15, "d_std": 8, "arrival_average": 90, "arrival_std": 25, "leaves_average": 330, "leaves_std": 90, "stay_average": 100, "stay_std": 30, "share": 0.23},

               "Popular": {"pop_average": 17, "pop_std": 5, "own_average": 6, "own_std": 1, "d_average": 75, "d_std": 10, "arrival_average": 0, "arrival_std": 20, "leaves_average": 475, "leaves_std": 60, "stay_average": 65, "stay_std": 10, "share": 0.30},
               "Loyalists": {"pop_average": 6, "pop_std": 2, "own_average": 31, "own_std": 5, "d_average": 30, "d_std": 15, "arrival_average": 30, "arrival_std": 15, "leaves_average": 540, "leaves_std": 60, "stay_average": 140, "stay_std": 15, "share": 0.14},
               "Balanced": {"pop_average": 16, "pop_std": 4, "own_average": 13, "own_std": 4, "d_average": 20, "d_std": 15, "arrival_average": 60, "arrival_std": 10, "leaves_average": 490, "leaves_std": 90, "stay_average": 35, "stay_std": 20, "share": 0.34}}



pubs = {
    0:  {"name": "Röda rummet",     "program": "A",    "capacity": np.floor(40/5),  "open": 120, "close": 600, "popularity": 0.7, "staying": 0.1, "open": False},
    1:  {"name": "Sigurd",          "program": "V",    "capacity": np.floor(50/5),  "open": 120, "close": 600, "popularity": 0.7, "staying": 0.5, "open": False},
    2:  {"name": "Focus",           "program": "F",    "capacity": np.floor(110/5), "open": 0,   "close": 360, "popularity": 0.4, "staying": 0.5, "open": False},
    3:  {"name": "12:an",           "program": "H",    "capacity": np.floor(90/5),  "open": 0,   "close": 360, "popularity": 0.5, "staying": 0.3, "open": False},
    4:  {"name": "Golden-I",        "program": "I",    "capacity": np.floor(80/5),  "open": 120, "close": 600, "popularity": 0.4, "staying": 0.3, "open": False},
    5:  {"name": "Kaos",            "program": "KfKb", "capacity": np.floor(50/5),  "open": 120, "close": 480, "popularity": 0.65, "staying": 0.4, "open": False},
    6:  {"name": "Kajsabaren",      "program": "E",    "capacity": np.floor(85/5),  "open": 13,  "close": 480, "popularity": 0.6, "staying": 0.7, "open": False},
    7:  {"name": "Hubben 2.2",      "program": "IT",   "capacity": np.floor(75/5),  "open": 31,  "close": 540, "popularity": 0.65, "staying": 0.7, "open": False},
    8:  {"name": "Häks",            "program": "K",    "capacity": np.floor(50/5),  "open": 120, "close": 480, "popularity": 0.7, "staying": 0.3, "open": False},
    9:  {"name": "GD Foajén",       "program": "M",    "capacity": np.floor(60/5),  "open": 120, "close": 600, "popularity": 0.1, "staying": 0.3, "open": False},
    10: {"name": "Basen",           "program": "D",    "capacity": np.floor(70/5),  "open": 120, "close": 480, "popularity": 0.65, "staying": 1.0, "open": False},
    11: {"name": "Zaloonen",        "program": "Z",    "capacity": np.floor(70/5),  "open": 120, "close": 480, "popularity": 0.75, "staying": 0.7, "open": False},
    12: {"name": "Järnvägsvagnen",  "program": "TD",   "capacity": np.floor(75/5),  "open": 60,  "close": 480, "popularity": 0.85, "staying": 0.1, "open": False},
    13: {"name": "Globala Punkten", "program": "GS",   "capacity": np.floor(70/5),  "open": 120, "close": 480, "popularity": 0.8, "staying": 0.5, "open": False},
    14: {"name": "Wijkanders",      "program": None,   "capacity": np.floor(150/5), "open": 0,   "close": 300, "popularity": 0.5, "staying": 0.4, "open": False},
    15: {"name": "Gasquen",         "program": None,   "capacity": np.floor(350/5), "open": 180, "close": 480, "popularity": 0.7, "staying": 0.6, "open": False},
    16: {"name": "JA Pripps",       "program": None,   "capacity": np.floor(150/5), "open": 0,   "close": 480, "popularity": 0.4, "staying": 0.3, "open": False},
    17: {"name": "Rotary",          "program": None,   "capacity": np.floor(50/5),  "open": 0,   "close": 420, "popularity": 0.05, "staying": 0.1, "open": False},
    18: {"name": "Café Bulten",     "program": None,   "capacity": np.floor(90/5),  "open": 60,  "close": 480, "popularity": 1.0, "staying": 0.6, "open": False},
}

sections = {"A": 0.052, "V": 0.087, "F": 0.079, "H": 0.083, "I": 0.052, "KfKb": 0.028,
 "E": 0.060, "IT": 0.048, "K": 0.028, "M": 0.097, "D": 0.062, "Z": 0.052,

 "TD": 0.030, "GS": 0.024, "Other": 0.217}




     

if __name__ == "__main__":
    N_RUNS = 1                       # the pub graphs average over this many nights
    data_runs, wait_runs = [], []
    
    #for strategies in strategies_list:
    for rep in range(N_RUNS):
        random.seed(42 + rep)         # the model draws from `random`, so seed it for repeatable runs


        rng = np.random.default_rng(seed = 42 + rep)

        model = Model(1, 10*60, NUM_AGENTS, sections, agent_types, walktimes, pubs, rng)
        data, ind_state, ind_pubs, state_log, pub_log, wait_log = model.run(rng)
        data_runs.append(data)

        wait_runs.append(wait_log)
        first_model, first_state_log, first_pub_log = model, state_log, pub_log

        fig, axes = plt.subplots(4, 5, figsize = (20,14), sharex = True)

        for ax, (name, stats) in zip(axes.flat, data.items()):
            for key, values in stats.items():
                ax.plot(values, label = key)
            ax.set_title(name)
        axes.flat[0].legend()
        fig.tight_layout()
        plt.show()

        fig, axes = plt.subplots(2, 1, sharex = True, figsize= (12,7))
        t = range(len(ind_state))

        axes[0].step(t, ind_state, where = "post")
        axes[0].set_yticks(range(len(states_lst)), states_lst)
        axes[0].set_ylim(-0.5, len(states_lst) - 0.5)
        axes[0].set_title("Tracked agent")

        axes[1].step(t, np.array(ind_pubs, dtype=float), where = "post", color = "tab:orange")
        axes[1].set_yticks(list(pubs.keys()), [p["name"] for p in pubs.values()])
        axes[1].set_ylim(-0.5, len(pubs) - 0.5)
        axes[1].set_xlabel("minutes after 17:00")

        for ax in axes:
            ax.grid(alpha = 0.3)
        fig.tight_layout()
        plt.show()
        

