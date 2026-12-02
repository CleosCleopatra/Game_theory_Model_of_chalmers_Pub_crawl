import numpy as np
from optimal_agent import *
from pub2 import *
import random
import math

# Definitions of indeces, based on the state variable in Agent class:
states_lst = ["not arrived","without pub","walking","in queue","in pub"]


agent_types = {"type 1": {"a_average": 5, "a_std": 1, "b_average": 20, "b_std": 5, "d_average": 1, "d_std": 1, "arrival_average": 50, "arrival_std": 50, "leaves_average": 60 * 5, "leaves_std": 120, "stay_average": 120, "stay_std": 30, "share": 0.25},
               "type 2": {"a_average": 20, "a_std": 5, "b_average": 5, "b_std": 1, "d_average": 2, "d_std": 8, "arrival_average": 15, "arrival_std": 10, "leaves_average": 60 * 8, "leaves_std": 60, "stay_average": 40, "stay_std": 10, "share": 0.50},
               "type 3": {"a_average": 10, "a_std": 2, "b_average": 10, "b_std": 2, "d_average": 3, "d_std": 10, "arrival_average": 45, "arrival_std": 25, "leaves_average": 60 * 6, "leaves_std": 60, "stay_average": 360, "stay_std": 20, "share": 0.25}}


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

sections = {"A": 0.052, "V": 0.087, "F": 0.079, "H": 0.083, "I": 0.052, "KfKb": 0.028,
 "E": 0.060, "IT": 0.048, "K": 0.028, "M": 0.097, "D": 0.062, "Z": 0.052,
 "TD": 0.030, "GS": 0.024, "Other": 0.217}

# The numpy array containing the walktimes between pubs
# Use walktimes[current_pub,destination_pub] to find the number
walktimes = np.loadtxt("./walktimes.csv",dtype=int,delimiter=",")

class Agent:
    def __init__(self, agent_id, max_walking_dist, pubs):
        self.agent_id = agent_id
        self.section = None
        self.pubs_list = np.zeros(len(pubs))
        self.pubs_since_last = 0
        self.w_pop = 0
        self.w_own = 0
        self.d = 0
        self.arrival_time = 0
        self.leave_time = 10 * 60
        self.staying_time_avg = 60
        self.staying_time_std = 10
        self.leaving_pub_time = np.inf
        self.max_walking_dist = max_walking_dist

        self.position = random.choice(pubs)

        self.state = 0 #0: has not arrived/ has left, 1: without pub, 2: walking, 3: in queue, 4: in pub

    def set_values(self, agent_type, agent_dict, finish_time):
        self.pop = random.gauss(mu = agent_dict[agent_type]["a_average"], sigma = agent_dict[agent_type]["a_std"])
        self.own = random.gauss(mu = agent_dict[agent_type]["b_average"], sigma = agent_dict[agent_type]["b_std"])

        self.d = random.gauss(mu = agent_dict[agent_type]["d_average"], sigma = agent_dict[agent_type]["d_std"])
        self.arrival_time = min(max(0, int(random.gauss(mu = agent_dict[agent_type]["arrival_average"], sigma = agent_dict[agent_type]["arrival_std"]))), finish_time-2)
        self.leave_time = min(max(self.arrival_time, int(random.gauss(mu = agent_dict[agent_type]["leaves_average"], sigma = agent_dict[agent_type]["leaves_std"]))), finish_time-1)
        self.staying_time_std = int(agent_dict[agent_type]["stay_average"])
        self.staying_time_avg = int(agent_dict[agent_type]["stay_std"])

    def set_section(self, section):
        self.section = section


    def decide_which_pub(self, pubs):
        score_list = []
        top_part_softmax = []
        sum_softmax = 0
        for pub in pubs:
            print(f"Here pub is {pub}") 
            score = self.score_pub(pub)
            score_list.append(score)
            top = np.exp(score / self.randomness)
            top_part_softmax.append(top)
            sum_softmax += top

        softmax = [top / (sum_softmax - top) for top in top_part_softmax]

        pub_before = False
        while not pub_before:

            pub_chosen = random.choices(pubs, weights=softmax)[0]
            pub_id = pub_chosen.get_index()
            if self.pubs_list[pub_id] != 1:
                pub_before = True
        return pub_chosen

    def let_into_pub(self, pub_arriving_at, model):
        model.remove_from_moving(self)
        if pub_arriving_at is None:
            print("1")
        self.update_state(4, pub_arriving_at)
        self.generate_leaving_pub_time(pub_arriving_at)

    def get_leaving_time(self, time_stamp):
        return self.leave_time == time_stamp
    
    def score_pub(self, pub):
        try:
            popularity_score = pub.get_popularity()
        except: 
            print(f"pub is {pub}")
        walking_distance = pub.get_distance(self.position)
        section = pub.get_section()
        section_matches = 0
        if section == self.section:
            section_matches = 1
        score = max(0, self.w_pop * popularity_score + self.w_own * section_matches - walking_distance)

        return score

    def set_position():
        """"""

    def get_leaving_pub(self, time_stamp):
        return time_stamp >= self.leaving_pub_time

    def get_arrival_time(self, time_stamp):
        return self.arrival_time == time_stamp

    def get_state(self):
        print(f"self position {self.position}")
        return self.state, self.position
    
    def update_state(self, state_to, pub):
        self.state = state_to
        if pub is None:
            print(f"pub is here none, state is {state_to}")
        if state_to != 0 and state_to != 1:
            if pub is None:
                print(f"Pub is none for some reason, state to is {state_to}")
            self.position = pub

    def if_arrive_at_pub(self, time_stamp):
        return self.arrival_time == time_stamp

    def generate_leaving_pub_time(self, arrival_time):
        """
        Decides when to leave the pub we have just entered
        """
        time_at_pub = random.gauss(mu = self.staying_time_avg, sigma = self.staying_time_std)
        leaving_time = arrival_time + time_at_pub
        self.leaving_pub_time = leaving_time

        
    def stay_in_queue(self, pub, queue_length):
        """
        Decides whether to enter the queue at a pub we have just arrived at
        """
        print(f"and here is it {pub}")
        score = self.score_pub(pub)
        staying_val = MIN_STAYING_TIME + STAYING_RANGE * pub.get_staying()
        waiting_time = (queue_length +1) * (staying_val/ pub.get_capacity)
        
        if waiting_time < self.d:
            pub.add_agent_to_queue(self)
            if pub is None:
                print("2")
            self.update_state(3, pub)


        
    def deciding_and_starting_walking(self, pubs, time_stamp, model):
        """
        Decides what pub to move to and starts walking
        """
        which_pub = self.decide_which_pub(pubs)
        distance_to_pub = self.position.get_distance(which_pub)
        self.arrival_time = time_stamp + distance_to_pub
        if which_pub is None:
            print("3")
        self.update_state(2, which_pub)
        return which_pub
        


class Model:
    def __init__(self, our_agents_strategy, finish_time, num_agents, section_fractions, agent_types, walktimes, pubs, rng):
        """
        Here we do all initalisations, both for the model
        as a whole an for the individual agents
        """
        self.agents_at_pub_crawl = []
        self.num_pubs = len(pubs)
        self.agents = [] #List of all agents
        self.agents_not_arrived = []
        self.pubs_not_yet_open = []
        self.agents_without_pub = []
        self.agents_moving = []
        self.time = 0 #minutes after 17:00
        self.finish_time = finish_time
        self.dict_pub_to_id = {} #constuct in initalisation
        self.walktimes = walktimes
        self.pubs_dict = pubs
        self.pubs = []

        self.create_pubs()
        self.create_agents(num_agents, section_fractions, agent_types, walktimes, self.pubs, rng)
        self.create_our_agent()

        print("initalisation done")

    def add_to_moving(self, agent):
        self.agents_moving.append(agent)


    def create_our_agent(self):
        """
        Testing our agent
        """
    def calc_max_walking_dist(self, walktimes):
        walk_list = []
        for pub_a in self.pubs:
            for pub_b in self.pubs:
                walk_list.append(walktimes[pub_a.get_index(), pub_b.get_index()])

        print("max walking dist calculated")
        return max(walk_list)

    def create_agents(self, num_agents, section_fractions, agent_types, walktimes, pubs, rng):
        """initalise all agents and add them 
        to the list of agents
        """
        max_walking_dist = self.calc_max_walking_dist(walktimes)
        for i in range(num_agents):      
            agent = Agent(i, max_walking_dist, pubs)
            self.agents.append(agent)

        agents_without_section = self.agents.copy()
        self.agents_not_arrived = self.agents.copy()

        last_section = len(section_fractions.keys())
        last_type = len(agent_types.keys())

        for section in section_fractions.keys():
            section_fraction = section_fractions[section]
            if section == last_section:
                students_from_section =agents_without_section
            else:
                section_tot_numb = math.floor(section_fraction * num_agents)
                students_from_section = random.sample(agents_without_section, section_tot_numb)

            for student in students_from_section:
                agents_without_section.remove(student)
                student.set_section(section)

        agents_without_type = self.agents.copy()
        for agent_type in agent_types.keys():
            agent_fraction = agent_types[agent_type]["share"]
            if agent_type == last_type:
                students_of_agent_type = agents_without_type
            else:
                agent_tot_num = math.floor(agent_fraction * num_agents)
                print(f"Fraction: {agent_fraction}, num_agents: {num_agents}, agent_tot_num: {agent_tot_num}")
                students_of_agent_type = random.sample(agents_without_type, agent_tot_num)

            for student in students_of_agent_type:
                agents_without_type.remove(student)
                student.set_values(agent_type, agent_types, self.finish_time)





        print("agents created")
        
    def create_pubs(self):
        """
        Initalises all pubs and add them to the 
        list of pubs
        """
        for pub in self.pubs_dict.keys():
            pub_initalised = Pub(pub, self.pubs_dict[pub], walktimes)
            self.pubs.append(pub_initalised)


        print("pubs created")
        


    def add_agent_to_without_pub(self, id):
        self.agents_without_pub.append(id)
        print("4")
        id.update_state(1, None)

    def remove_agent_from_without_pub(self, id, state_to, pub_to):
        self.agents_without_pub.remove(id)
        if pub_to is None:
            print(f"5 and state to is {state_to}")
        id.update_state(state_to, pub_to)

    def remove_from_moving_list(self, id):
            self.agents_moving.remove(id)


    def step(self, rng):
        self.agents_leave_pub()
        self.agents_leave_pubcrawl()
        self.pubs_close()
        self.agents_arrive_at_pubcrawl()
        self.pubs_open()
        self.agents_choosing(rng)
        self.our_agents_choosing()
        self.agents_arrive_at_pub(rng)
        self.queue_moves()

    def our_agents_choosing(self):
        """
        Our agent choosing
        """

    def agents_leave_pub(self):
        for pub in self.pubs:
            people_inside = pub.whose_inside()
            for people in people_inside:
                if_leaving = people.get_leaving_pub(self.time)
                if if_leaving:
                    self.add_agent_to_without_pub(people)

    def agents_leave_pubcrawl(self):
        
        for agent in self.agents_at_pub_crawl:
            if agent.get_leaving_time(self.time):
                self.agents_at_pub_crawl.remove(agent)
                state, pub = agent.get_state()
                print("6")
                agent.update_state(0, None)
                print(f"time now is {self.time}")
                if state == 1:
                    self.agents_without_pub.remove(agent)
                elif state == 2:
                    self.agents_moving.remove(agent)
                elif state == 3:
                    pub.remove_from_queue(agent)
                else: 
                    pub.remove_agent(agent)


    def pubs_close(self):
        for pub in self.pubs:
            if_closing = pub.get_closing(self.time)
            if if_closing:
                people_in_pub_and_queue = pub.close()
                for people in people_in_pub_and_queue:
                    self.add_agent_to_without_pub(people, 1, None)

    def agents_arrive_at_pubcrawl(self):
        print(f"Len not arrived = {len(self.agents_not_arrived)}")
        for agent in self.agents_not_arrived: 
            
            arriving = agent.get_arrival_time(self.time)
            if arriving:
                self.agents_not_arrived.remove(agent)
                self.add_agent_to_without_pub(agent)
                self.agents_at_pub_crawl.append(agent)

    def agents_arrive_at_pub(self, rng):
        queue_list = np.zeros(self.num_pubs)
        empty_list = np.zeros(self.num_pubs)
        for pub in self.pubs:
            queue = pub.get_queue()
            empty = pub.get_num_empty_spots() #Checks num of empty spots inside

            id = pub.get_index()
            empty_list[id] = empty
            queue_list[id] = queue
        for agent in self.agents_moving:
            if_arriving_at_pub = agent.if_arrive_at_pub(self.time)
            if if_arriving_at_pub:
                _, pub_arriving_at = agent.get_state()
                id_pub_arriving_at = pub_arriving_at.get_index()
                num_empty = empty_list[id_pub_arriving_at]
                if num_empty > 0:
                    pub_arriving_at.add_agent_to_inside(agent)
                    self.remove_from_moving_list(agent)
                    agent.let_into_pub(4, pub_arriving_at)

                else:
                    print(f"I am sending {id_pub_arriving_at}")
                    if_stay_in_queue = agent.stay_in_queue(pub_arriving_at, queue_list[id_pub_arriving_at])
                    if if_stay_in_queue:
                        if pub_arriving_at is None:
                            print("7")
                        agent.update_state(3, pub_arriving_at)
                        pub_arriving_at.add_agent_to_queue(agent)
                        self.remove_from_moving_list(agent)
                        self.remove_agent_from_without_pub(agent)

    def queue_moves(self):
        for pub in self.pubs:
            let_inside = pub.move_queue() #returns list of who has been let inside
            for agent in let_inside: 
                agent.let_into_pub(pub)



    


    def pubs_open(self):
        """
        Pubs that are supposed to be opened are opened and initalised
        """

    def agents_choosing(self, rng):
        """
        remove them from moving list and add them to without list, change their state
        """
        for agent in self.agents_without_pub:
            pub_walking_towards = agent.deciding_and_starting_walking(self.pubs, self.time, self)
            self.add_to_moving(agent)
            if pub_walking_towards is None:
                print(f"pub walking roward is {pub_walking_towards}")
            self.remove_agent_from_without_pub(agent, 2, pub_walking_towards)
            
             





    def collect_data(self):
        """
        Collecting the data
        """

    def run(self, rng):
        """
        runs the code
        """
        #test_run_still = True #delete
        agents_without_pub_list = []
        while self.time < self.finish_time: #and test_run_still:
            self.step(rng)
            #if len(self.agents_without_pub) == 0:
            #    test_run_still = False
            print(f"time is {self.time}, len of agents without pub {len(self.agents_without_pub)}")
            self.time += 1
            agents_without_pub_list.append(len(self.agents_without_pub))

        return agents_without_pub_list
        

import matplotlib.pyplot as plt
if __name__ == "__main__":
    #for strategies in strategies_list:
    for rep in range(1):
        rng = np.random.default_rng(seed = 42 + rep)
        num_agents = 2000
        data = Model(1, 10*60, num_agents, sections, agent_types, walktimes, pubs, rng).run(rng)
        plt.plot(data)
        plt.show()
