import numpy as np
from optimal_agent import *
from pub2 import *
from agent import *
import random
import math
import matplotlib.pyplot as plt


# Definitions of indeces, based on the state variable in Agent class:
states_lst = ["not arrived","without pub","walking","in queue","in pub"]


agent_types = {"First timers": {"pop_average": 6, "pop_std": 1, "own_average": 13, "own_std": 5, "d_average": 15, "d_std": 8, "arrival_average": 90, "arrival_std": 25, "leaves_average": 330, "leaves_std": 90, "stay_average": 100, "stay_std": 30, "share": 0.23},
               "Popular": {"pop_average": 17, "pop_std": 5, "own_average": 6, "own_std": 1, "d_average": 75, "d_std": 10, "arrival_average": 0, "arrival_std": 20, "leaves_average": 475, "leaves_std": 60, "stay_average": 65, "stay_std": 10, "share": 0.30},
               "Loyalists": {"pop_average": 6, "pop_std": 2, "own_average": 31, "own_std": 5, "d_average": 30, "d_std": 15, "arrival_average": 30, "arrival_std": 15, "leaves_average": 540, "leaves_std": 60, "stay_average": 140, "stay_std": 15, "share": 0.14},
               "Balanced": {"pop_average": 16, "pop_std": 4, "own_average": 13, "own_std": 4, "d_average": 20, "d_std": 15, "arrival_average": 60, "arrival_std": 10, "leaves_average": 490, "leaves_std": 90, "stay_average": 35, "stay_std": 20, "share": 0.34}}

MIN_STAYING_TIME = 15
STAYING_RANGE = 100
RANDOMNESS_SCORE = 2.0
NUM_AGENTS = 340
MAX_WALKING_DIST  = 30


pubs = {
    0:  {"name": "Röda rummet",     "program": "A",    "capacity": np.floor(40/5),  "open": 120, "close": 600, "popularity": 0.7, "staying": 0.1},
    1:  {"name": "Sigurd",          "program": "V",    "capacity": np.floor(50/5),  "open": 120, "close": 600, "popularity": 0.7, "staying": 0.5},
    2:  {"name": "Focus",           "program": "F",    "capacity": np.floor(110/5), "open": 0,   "close": 360, "popularity": 0.4, "staying": 0.5},
    3:  {"name": "12:an",           "program": "H",    "capacity": np.floor(90/5),  "open": 0,   "close": 360, "popularity": 0.65, "staying": 0.6},
    4:  {"name": "Golden-I",        "program": "I",    "capacity": np.floor(80/5),  "open": 120, "close": 600, "popularity": 0.65, "staying": 0.5},
    5:  {"name": "Kaos",            "program": "KfKb", "capacity": np.floor(50/5),  "open": 120, "close": 480, "popularity": 0.65, "staying": 0.4},
    6:  {"name": "Kajsabaren",      "program": "E",    "capacity": np.floor(85/5),  "open": 13,  "close": 480, "popularity": 0.6, "staying": 0.7},
    7:  {"name": "Hubben 2.2",      "program": "IT",   "capacity": np.floor(75/5),  "open": 31,  "close": 540, "popularity": 0.5, "staying": 0.7},
    8:  {"name": "Häks",            "program": "K",    "capacity": np.floor(50/5),  "open": 120, "close": 480, "popularity": 0.7, "staying": 0.3},
    9:  {"name": "GD Foajén",       "program": "M",    "capacity": np.floor(60/5),  "open": 120, "close": 600, "popularity": 0.1, "staying": 0.6},
    10: {"name": "Basen",           "program": "D",    "capacity": np.floor(70/5),  "open": 120, "close": 480, "popularity": 0.7, "staying": 0.9},
    11: {"name": "Zaloonen",        "program": "Z",    "capacity": np.floor(70/5),  "open": 120, "close": 480, "popularity": 0.85, "staying": 0.7},
    12: {"name": "Järnvägsvagnen",  "program": "TD",   "capacity": np.floor(75/5),  "open": 60,  "close": 480, "popularity": 0.85, "staying": 0.1},
    13: {"name": "Globala Punkten", "program": "GS",   "capacity": np.floor(70/5),  "open": 120, "close": 480, "popularity": 0.8, "staying": 0.5},
    14: {"name": "Wijkanders",      "program": None,   "capacity": np.floor(150/5), "open": 0,   "close": 300, "popularity": 0.3, "staying": 0.4},
    15: {"name": "Gasquen",         "program": None,   "capacity": np.floor(350/5), "open": 180, "close": 480, "popularity": 0.5, "staying": 0.6},
    16: {"name": "JA Pripps",       "program": None,   "capacity": np.floor(150/5), "open": 0,   "close": 480, "popularity": 0.3, "staying": 0.7},
    17: {"name": "Rotary",          "program": None,   "capacity": np.floor(50/5),  "open": 0,   "close": 420, "popularity": 0.1, "staying": 0.5},
    18: {"name": "Café Bulten",     "program": None,   "capacity": np.floor(90/5),  "open": 60,  "close": 480, "popularity": 0.9, "staying": 0.5},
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
        self.tracking = False #Remove?
        ###

        self.state = 0 #0: has not arrived/ has left, 1: without pub, 2: walking, 3: in queue, 4: in pub

    def tracking_init(self, whether): 
        if whether: 
            self.tracking = True


    def set_values(self, agent_type, agent_dict, finish_time):
        self.w_pop = random.gauss(mu = agent_dict[agent_type]["pop_average"], sigma = agent_dict[agent_type]["pop_std"])
        self.w_own = random.gauss(mu = agent_dict[agent_type]["own_average"], sigma = agent_dict[agent_type]["own_std"])

        self.d = random.gauss(mu = agent_dict[agent_type]["d_average"], sigma = agent_dict[agent_type]["d_std"])
        self.arrival_time = min(max(0, int(random.gauss(mu = agent_dict[agent_type]["arrival_average"], sigma = agent_dict[agent_type]["arrival_std"]))), finish_time-2)
        self.leave_time = min(max(self.arrival_time, int(random.gauss(mu = agent_dict[agent_type]["leaves_average"], sigma = agent_dict[agent_type]["leaves_std"]))), finish_time-1)
        self.staying_time_std = int(agent_dict[agent_type]["stay_std"])
        self.staying_time_avg = int(agent_dict[agent_type]["stay_average"])

        self.agent_type = agent_type

    def set_section(self, section):
        self.section = section


    def decide_which_pub(self, pubs):
        # Only consider open pubs this agent has not visited yet.
        # Returns None if there is no such pub (the agent then waits).
        candidates = [pub for pub in pubs if self.pubs_list[pub.get_index()] != 1]
        if len(candidates) == 0:
            return None

        scores = np.array([self.score_pub(pub) for pub in candidates]) / RANDOMNESS_SCORE
        weights = np.exp(scores - scores.max())  # softmax (shifted to avoid overflow)
        weights = weights / weights.sum()

        return random.choices(candidates, weights=weights)[0]

    def let_into_pub(self, pub_arriving_at, current_time):
        if pub_arriving_at is None:
            print("1")
        self.update_state(4, pub_arriving_at)
        self.pubs_list[pub_arriving_at.get_index()] = 1
        self.generate_leaving_pub_time(pub_arriving_at, current_time)

    def get_leaving_time(self, time_stamp):
        return time_stamp >= self.leave_time
    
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
        return self.state, self.position
    
    def update_state(self, state_to, pub):
        self.state = state_to

        if state_to != 0 and state_to != 1:
            if pub is None:
                print(f"Pub is none for some reason, state to is {state_to}")

            self.position = pub
            

    def if_arrive_at_pub(self, time_stamp):
        return self.arrival_time == time_stamp

    def generate_leaving_pub_time(self, pub, arrival_time):
        """
        Decides when to leave the pub we have just entered
        """
        factor = 0.5 + pub.get_staying()  #######
        time_at_pub = random.gauss(mu = self.staying_time_avg, sigma = self.staying_time_std) * factor
        time_at_pub = max(5, time_at_pub)
        self.leaving_pub_time = arrival_time + time_at_pub

        
    def stay_in_queue(self, pub, queue_length):
        """
        Decides whether to enter the queue at a pub we have just arrived at
        """
        score = self.score_pub(pub)
        staying_val = MIN_STAYING_TIME + STAYING_RANGE * pub.get_staying()
        waiting_time = (queue_length +1) * (staying_val/ pub.get_capacity())


        if waiting_time < self.d:
            return True
        return False


        
    def deciding_and_starting_walking(self, pubs, time_stamp, model):
        """
        Decides what pub to move to and starts walking
        """
        which_pub = self.decide_which_pub(pubs)
        if which_pub is None:
            return None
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
        #agents
        self.agents = [] #List of all agents
        self.agents_at_pub_crawl = [] 
        self.agents_not_arrived = []
        self.agents_without_pub = []
        self.agents_moving = []
        self.agents_who_have_left = []
        self.agents_in_queue = []
        self.agents_inside_pubs = []

        #pubs
        self.num_pubs = len(pubs)
        self.pubs = []
        self.pubs_opened = []
        self.pubs_not_yet_open = []
        self.dict_pub_to_id = {} #constuct in initalisation
        self.pubs_dict = pubs

        self.time = 0 #minutes after 17:00
        self.finish_time = finish_time
        self.walktimes = walktimes

        self.create_pubs()
        self.create_agents(num_agents, section_fractions, agent_types, walktimes, self.pubs, rng)
        self.create_our_agent()

        print("initalisation done")

    ##Initialisation##
    def create_our_agent(self):
        """
        Creating our agent
        """

    def create_agents(self, num_agents, section_fractions, agent_types, walktimes, pubs, rng):
        """initalise all agents and add them 
        to the list of agents
        """
        for i in range(num_agents):      
            agent = Agent(i, MAX_WALKING_DIST, pubs)
            self.agents.append(agent)

        agents_without_section = self.agents.copy()
        self.agents_not_arrived = self.agents.copy()

        last_section = list(section_fractions.keys())[-1]
        last_type = list(agent_types.keys())[-1]

        for section in section_fractions.keys():
            section_fraction = section_fractions[section]
            if section == last_section:
                students_from_section =agents_without_section
            else:
                section_tot_numb = math.floor(section_fraction * num_agents)
                students_from_section = random.sample(agents_without_section, section_tot_numb)

            for student in list(students_from_section):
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

            for student in list(students_of_agent_type):
                agents_without_type.remove(student)
                student.set_values(agent_type, agent_types, self.finish_time)


        self.to_track = self.agents[0]
        self.to_track.tracking_init(True)

        print("agents created")

    def create_pubs(self):
            """
            Initalises all pubs and add them to the 
            list of pubs
            """
            for pub in self.pubs_dict.keys():
                pub_initalised = Pub(pub, self.pubs_dict[pub], walktimes)
                self.pubs.append(pub_initalised)
    
            self.pubs_not_yet_open = self.pubs.copy()
    
    
            print("pubs created")

    ##Append and remove##
    def moving_people_between(self, id, from_list, to_list, state, pub):
        #["not arrived","without pub","walking","in queue","in pub"]

        to_list.append(id)
        from_list.remove(id)
        id.update_state(state, pub)

    def step(self, rng):
        self.agents_leave_pub()
        self.agents_leave_pubcrawl()
        self.pubs_close()
        self.agents_arrive_at_pubcrawl()
        self.pubs_open()
        self.agents_choosing(rng)
        self.our_agents_choosing()
        self.queue_moves()               # free spots go to the queue first...
        self.agents_arrive_at_pub(rng)   # ...so newcomers can't walk past it
        for pub in self.pubs:
            name = pub.get_name()
            num_queueing = pub.get_queue()
            num_inside = len(pub.whose_inside())
            num_walking_towards = pub.get_walking_towards()
            self.agents_in_pubs[name]["queueing"].append(num_queueing)
            self.agents_in_pubs[name]["inside"].append(num_inside)
            self.agents_in_pubs[name]["walking_towards"].append(num_walking_towards)
        state, pos = self.to_track.get_state()
        self.track_state.append(state)
        self.track_pub.append(pos.get_index() if state in (2,3,4) else np.nan)

        for i, a in enumerate(self.agents):
            self.state_log[self.time, i] = a.state
            if a.state in (2,3,4):
                self.pub_log[self.time, i] = a.position.get_index()


    ##Steps##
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
                    pub.remove_agent(people)
                    self.moving_people_between(people, self.agents_inside_pubs, self.agents_without_pub, 1, None)

    def agents_leave_pubcrawl(self):
        
        for agent in list(self.agents_at_pub_crawl):
            if agent.get_leaving_time(self.time):
                self.agents_who_have_left.append(agent)
                self.agents_at_pub_crawl.remove(agent)
                state, pub = agent.get_state()
                agent.update_state(0, None)
                if state == 1:
                    self.agents_without_pub.remove(agent)
                elif state == 2:
                    self.agents_moving.remove(agent)
                    pub.update_walking_towards(-1)
                elif state == 3:
                    pub.remove_from_queue(agent)
                    self.agents_in_queue.remove(agent)
                else:
                    pub.remove_agent(agent)
                    self.agents_inside_pubs.remove(agent)


    def pubs_close(self):
        for pub in self.pubs:
            if_closing = pub.get_closing(self.time)
            if if_closing:
                if pub in self.pubs_opened:
                    self.pubs_opened.remove(pub)  # closed pubs can no longer be chosen
                people_in_pub_and_queue = pub.close()
                for people in people_in_pub_and_queue:

                    self.agents_without_pub.append(people)
                    people.update_state(1, None)
                    try:
                        self.agents_in_queue.remove(people)
                    except: 
                        self.agents_inside_pubs.remove(people)

    def agents_arrive_at_pubcrawl(self):

        for agent in list(self.agents_not_arrived): 
            
            arriving = agent.get_arrival_time(self.time)
            if arriving:
                self.moving_people_between(agent, self.agents_not_arrived, self.agents_at_pub_crawl, 1, None)
                self.agents_without_pub.append(agent)

    def agents_arrive_at_pub(self, rng):
        queue_list = np.zeros(self.num_pubs)
        empty_list = np.zeros(self.num_pubs)
        for pub in self.pubs:
            queue = pub.get_queue()
            empty = pub.get_num_empty_spots() #Checks num of empty spots inside

            id = pub.get_index()
            empty_list[id] = empty
            queue_list[id] = queue
        for agent in list(self.agents_moving):
            if_arriving_at_pub = agent.if_arrive_at_pub(self.time)
            if if_arriving_at_pub:
                _, pub_arriving_at = agent.get_state()
                id_pub_arriving_at = pub_arriving_at.get_index()
                num_empty = empty_list[id_pub_arriving_at]
                pub_arriving_at.update_walking_towards(-1)
                self.agents_moving.remove(agent)
                if num_empty > 0:
                    # Enter: the pub must know about the agent, and the agent needs a leaving time
                    self.waits.append((id_pub_arriving_at, self.time, 0))
                    pub_arriving_at.add_agent_to_inside(agent)
                    agent.let_into_pub(pub_arriving_at, self.time)
                    self.agents_inside_pubs.append(agent)
                    empty_list[id_pub_arriving_at] -= 1

                elif pub_arriving_at.is_open and agent.stay_in_queue(pub_arriving_at, queue_list[id_pub_arriving_at]):
                    self.agents_in_queue.append(agent)
                    agent.update_state(3, pub_arriving_at)
                    pub_arriving_at.add_agent_to_queue(agent)
                    queue_list[id_pub_arriving_at] += 1
                    agent.queue_start = self.time

                else:
                    # Queue too long (or pub closed while walking): pick a new pub next step
                    self.agents_without_pub.append(agent)
                    agent.update_state(1, None)


    def queue_moves(self):
        for pub in self.pubs:
            let_inside = pub.move_queue() #returns list of who has been let inside
            for agent in list(let_inside): 
                self.agents_in_queue.remove(agent)
                self.agents_inside_pubs.append(agent)
                agent.let_into_pub(pub, self.time)
                self.waits.append((pub.get_index(), self.time, self.time - agent.queue_start))

    def pubs_open(self):
        for pub in list(self.pubs_not_yet_open):
            open = pub.get_opening(self.time)
            if open:
                self.pubs_not_yet_open.remove(pub)
                self.pubs_opened.append(pub)
                pub.open_pub()
        """
        Pubs that are supposed to be opened are opened and initalised
        """

    def agents_choosing(self, rng):
        """
        remove them from moving list and add them to without list, change their state
        """
        for agent in list(self.agents_without_pub):
            pub_walking_towards = agent.deciding_and_starting_walking(self.pubs_opened, self.time, self)
            if pub_walking_towards is None:
                continue  # no open, unvisited pub right now: wait

            self.moving_people_between(agent, self.agents_without_pub, self.agents_moving, 2, pub_walking_towards)
            pub_walking_towards.update_walking_towards(1)

    def collect_data_init(self):
        """
        Initalises data collection
        """

    def collect_data(self, step):
        """
        Collects data at each step
        """    

    def run(self, rng):
        """
        runs the code
        """
        self.state_log = np.zeros((self.finish_time, len(self.agents)), dtype=int)
        self.pub_log = np.full((self.finish_time, len(self.agents)), -1)
        self.waits = []


        self.track_state = []
        self.track_pub = []
        self.agents_without_pub_list = []
        self.agents_at_home = []
        self.agents_in_pubs = {}
        for pub in self.pubs:
            self.agents_in_pubs[pub.get_name()] = {"queueing": [], "inside": [], "walking_towards": []}

        self.first_agents_state = []
        self.first_agents_pub = []
        while self.time < self.finish_time: #and test_run_still:
            self.step(rng)

            num_agents_list = len(self.agents)
            num_agents_combined = len(self.agents_at_pub_crawl) + len(self.agents_not_arrived) + len(self.agents_who_have_left)
            num_agents_at_pubcrawl = len(self.agents_without_pub) + len(self.agents_moving) + len(self.agents_in_queue) + len(self.agents_inside_pubs)

            if num_agents_list != NUM_AGENTS:
                print("Wrong num of agents")
            if NUM_AGENTS != num_agents_combined:
                print("Wrong num agents combined")
            if num_agents_at_pubcrawl != len(self.agents_at_pub_crawl):
                print(f"agents without pub: {len(self.agents_without_pub)}, agents_moving: {len(self.agents_moving)}, agents in queue: {len(self.agents_in_queue)}, in pubs {len(self.agents_inside_pubs)}, at pub crawl: {len(self.agents_at_pub_crawl)}")
            self.time += 1

        return self.agents_in_pubs, self.track_state, self.track_pub, self.state_log, self.pub_log, self.waits
############################## Plotting ##############################

    
        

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
        

