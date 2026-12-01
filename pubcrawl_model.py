import numpy as np
from optimal_agent import *

# Definitions of indeces, based on the state variable in Agent class:
states_lst = ["not arrived","without pub","walking","in queue","in pub"]


agent_types = {"type 1": {"a_average": 0.1, "a_std": 0.04, "b_average": 0.9, "b_std": 0.05, "c_average": 7, "c_std": 1, "d_average": 5, "d_std": 1, "arrival_average": 50, "arrival_std": 50, "leaves_average": 60 * 5, "leaves_std": 120, "stay_average": 120, "stay_std": 30, "share": 25},
               "type 2": {"a_average": 0.9, "a_std": 0.05, "b_average": 0.1, "b_std": 0.05, "c_average": 4, "c_std": 1, "d_average": 40, "d_std": 8, "arrival_average": 15, "arrival_std": 10, "leaves_average": 60 * 8, "leaves_std": 60, "stay_average": 40, "stay_std": 10, "share": 50},
               "type 3": {"a_average": 0.9, "a_std": 0.05, "b_average": 0.1, "b_std": 0.05, "c_average": 9, "c_std": 0.5, "d_average": 80, "d_std": 10, "arrival_average": 45, "arrival_std": 25, "leaves_average": 60 * 6, "leaves_std": 60, "stay_average": 360, "stay_std": 20, "share": 25}}

pubs = {
    0:  {"name": "Röda rummet",     "program": "A",    "capacity": 40,  "open": 120, "close": 600, "popularity": 0.5, "staying": 0.1},
    1:  {"name": "Sigurd",          "program": "V",    "capacity": 50,  "open": 120, "close": 600, "popularity": 0.4, "staying": 0.5},
    2:  {"name": "Focus",           "program": "F",    "capacity": 110, "open": 0,   "close": 360, "popularity": 0.6, "staying": 0.5},
    3:  {"name": "12:an",           "program": "H",    "capacity": 90,  "open": 0,   "close": 360, "popularity": 0.3, "staying": 1.0},
    4:  {"name": "Golden-I",        "program": "I",    "capacity": 80,  "open": 120, "close": 600, "popularity": 0.3, "staying": 0.5},
    5:  {"name": "Kaos",            "program": "KfKb", "capacity": 50,  "open": 120, "close": 480, "popularity": 0.5, "staying": 0.3},
    6:  {"name": "Kajsabaren",      "program": "E",    "capacity": 85,  "open": 13,  "close": 480, "popularity": 0.5, "staying": 0.7},
    7:  {"name": "Hubben 2.2",      "program": "IT",   "capacity": 75,  "open": 31,  "close": 540, "popularity": 0.3, "staying": 0.7},
    8:  {"name": "Häks",            "program": "K",    "capacity": 50,  "open": 120, "close": 480, "popularity": 0.5, "staying": 0.3},
    9:  {"name": "GD Foajén",       "program": "M",    "capacity": 60,  "open": 120, "close": 600, "popularity": 0.1, "staying": 0.6},
    10: {"name": "Basen",           "program": "D",    "capacity": 70,  "open": 120, "close": 480, "popularity": 0.8, "staying": 0.9},
    11: {"name": "Zaloonen",        "program": "Z",    "capacity": 70,  "open": 120, "close": 480, "popularity": 0.9, "staying": 0.7},
    12: {"name": "Järnvägsvagnen",  "program": "TD",   "capacity": 75,  "open": 60,  "close": 480, "popularity": 0.6, "staying": 0.1},
    13: {"name": "Globala Punkten", "program": "GS",   "capacity": 70,  "open": 120, "close": 480, "popularity": 0.9, "staying": 0.5},
    14: {"name": "Wijkanders",      "program": None,   "capacity": 150, "open": 0,   "close": 300, "popularity": 0.3, "staying": 0.4},
    15: {"name": "Gasquen",         "program": None,   "capacity": 350, "open": 180, "close": 480, "popularity": 0.5, "staying": 0.6},
    16: {"name": "JA Pripps",       "program": None,   "capacity": 150, "open": 0,   "close": 480, "popularity": 0.3, "staying": 0.7},
    17: {"name": "Rotary",          "program": None,   "capacity": 50,  "open": 0,   "close": 420, "popularity": 0.1, "staying": 0.6},
    18: {"name": "Café Bulten",     "program": None,   "capacity": 90,  "open": 60,  "close": 480, "popularity": 0.7, "staying": 0.5},
}

# The numpy array containing the walktimes between pubs
# Use walktimes[current_pub,destination_pub] to find the number
walktimes = np.loadtxt("./walktimes.csv",dtype=int,delimiter=",")

class Agent:
    def __init__(self, kind, agent_id, section, a, b, c, d, arrival_time, leave_time, staying_time, position):
        self.agent_id = agent_id
        self.section = section
        self.pubs_list = np.zeros(len(pubs))
        self.pubs_since_last = 0
        self.type = kind
        self.a = a
        self.b = b
        self.c = c
        self.d = d
        self.arrival_time = arrival_time
        self.leave_time = leave_time
        self.staying_time = staying_time

        self.position = position
        self.state = 0 #0: has not arrived, 1: without pub, 2: walking, 3: in queue, 4: in pub
    def remove(self):
        """
        remove agent
        """










class Model:
    def __init__(self, our_agents_strategy):
        """
        Here we do all initalisations, both for the model
        as a whole an for the individual agents
        """
        self.agents = [] #List of all agents
        self.agents_without_pub = []
        self.create_agents()

    def create_agents(self):
        """initalise all agents and add them 
        to the list of agents
        """

    def add_agent_to_without_pub(self, id):
        self.agents_without_pub.append(id)

    def remove_agent_to_without_pub(self, id):
        self.agents_without_pub.remove(id)

    def step(self):
        """
        What happens at each step
        """

    def collect_data(self):
        """
        Collecting the data
        """

    def run(self):
        """
        runs the code
        """


if __name__ == "__main__":
    for strategies in strategies_list:
        for rep in range(200):
            rng = np.random.default_rng(seed = 42)
            data = Model().run(rng)
