import numpy as np
from optimal_agent import *
import random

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
    def __init__(self, kind, agent_id, section, a, b, c, d, arrival_time, leave_time, staying_time_avg, staying_time_std, position, max_walking_dist):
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
        self.staying_time_avg = staying_time_avg
        self.staying_time_std = staying_time_std
        self.leaving_pub_time = np.inf
        self.max_walking_dist = max_walking_dist

        self.time_for_pub = None
        self.position = position
        self.state = 0 #0: has not arrived/ has left, 1: without pub, 2: walking, 3: in queue, 4: in pub

    def decide_which_pub(self, pubs):
        score_list = []
        for pub in pubs: 
            score = self.score_pub(pub)
            score_list.append(score)

        pub_chosen = random.choices(pubs, weights=score_list)
        return pub_chosen

    def get_leaving_time(self, time_stamp):
        return self.leave_time == time_stamp
    
    def score_pub(self, pub):
        popularity_score = pub.get_popularity()
        walking_score = pub.get_distance(self.position) / self.max_walking_dist
        section = pub.get_section()
        section_matches = 0
        if section == self.section:
            section_matches = 1
        score = popularity_score * self.a - walking_score * self.b + section_matches * self.c

        return score

    def set_position():
        """"""

    def get_arrival_time(self, time_stamp):
        return self.arrival_time == time_stamp

    def update_state(self, state_to, pub):
        self.state = state_to
        if state_to != 0 and state_to != 1:
            self.position = pub

    def if_arrive_at_pub(self, time_stamp):
        return self.arrival_time == time_stamp

    def generate_leaving_pub_time(self, arrival_time):
        time_at_pub = random.gauss(mu = self.staying_time_avg, sigma = self.staying_time_std)
        leaving_time = arrival_time + time_at_pub
        self.leaving_pub_time = leaving_time

        """
        Decides when to leave the pub we have just entered
        """
    def stay_in_queue(self, pub, queue_length):
        score_pub = self.score_pub(pub)
        waiting_time = (pub.get_staying() * queue_length) / pub.get_capacity()

        """
        Decides whether to enter the queue at a pub we have just arrived at
        """
    def deciding_and_starting_walking(self):
        """
        Decides what pub to move to and starts walking
        """










class Model:
    def __init__(self, our_agents_strategy, finish_time, num_pubs):
        """
        Here we do all initalisations, both for the model
        as a whole an for the individual agents
        """
        self.agents = [] #List of all agents
        self.agents_not_arrived = []
        self.pubs = []
        self.pubs_not_yet_open = []
        self.agents_without_pub = []
        self.agents_moving = []
        self.time = 0 #minutes after 17:00
        self.finish_time = finish_time
        self.dict_pub_to_id = {} #constuct in initalisation
        self.create_agents()
        self.create_our_agent()
        self.create_pubs()
        self.num_pubs = num_pubs

    def create_agents(self):
        """initalise all agents and add them 
        to the list of agents
        """
    def create_pubs(self):
        """
        Initalises all pubs and add them to the 
        list of pubs
        """


    def add_agent_to_without_pub(self, id):
        self.agents_without_pub.append(id)
        id.update_state(1, None)

    def remove_agent_to_without_pub(self, id, state_to):
        self.agents_without_pub.remove(id)
        id.update_state(state_to, None)

    def remove_from_moving_list(self, id):
            self.agents_moving.remove(id)


    def step(self):
        self.agents_leave()
        self.pubs_close()
        self.agents_arrive_at_pubcrawl()
        self.pubs_open()
        self.agents_choosing()
        self.our_agents_choosing()
        self.agents_arrive_at_pub()
        self.queue_moves()

    def agents_leave(self):
        for pub in self.pubs:
            people_inside = pub.whose_inside()
            for people in people_inside:
                if_leaving = people.get_leaving_time(self.time)
                if if_leaving:
                    self.add_agent_to_without_pub(people)
    def pubs_close(self):
        for pub in pubs:
            if_closing = pub.get_closing(self.time)
            if if_closing:
                people_in_pub_and_queue = pub.close()
                self.remove_agent_to_without_pub(people_in_pub_and_queue, 1)

    def agents_arrive_at_pubcrawl(self):
        for agent in self.agents_not_arrived: 
            arriving = agent.get_arrival_time(self.time)
            if arriving:
                self.agents_not_arrived.remove(agent)
                self.add_agent_to_without_pub(agent)

    def agents_arrive_at_pub(self):
        queue_list = np.zeros(self.num_pubs)
        empty_list = np.zeros(self.num_pubs)
        for pub in self.pubs:
            queue = pub.get_queue()
            empty = pub.get_num_empty_spots() #Checks num of empty spots inside
            id = self.dict_pub_to_id[pub]
            empty_list[id] = empty
            queue_list[id] = queue
        for agent in self.agents_moving:
            if_arriving_at_pub = agent.if_arrive_at_pub(self.time)
            if if_arriving_at_pub:
                pub_arriving_at = agent.get_pub_heading_to()
                id_pub_arriving_at = self.dict_pub_to_id[pub_arriving_at]
                num_empty = empty_list[id_pub_arriving_at]
                if num_empty > 0:
                    pub_arriving_at.add_agent_to_inside(agent)
                    self.remove_from_moving_list(agent)
                    agent.update_state(4, pub_arriving_at)
                    agent.generate_leaving_pub_time(pub_arriving_at)
                else:
                    if_stay_in_queue = agent.stay_in_queue(pub_arriving_at, queue_list[id_pub_arriving_at])
                    if if_stay_in_queue:
                        agent.update_state(3, pub_arriving_at)
                        pub_arriving_at.add_agent_to_queue(agent)
                        self.remove_from_moving_list(agent)
                        self.remove_agent_to_without_pub(agent)

    def queue_moves(self):
        for pub in self.pubs:
            pub.move_queue



    


    def pubs_open(self):
        """
        Pubs that are supposed to be opened are opened and initalised
        """

    def agents_choosing(self):
        for agent in self.agents_without_pub:
            agent.deciding_and_starting_walking()
            """
            remove them from moving list and add them to without list, change their state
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
