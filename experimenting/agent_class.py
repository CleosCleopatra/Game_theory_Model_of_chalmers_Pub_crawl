import numpy as np
from pub2 import Pub
import random
from rules_class import Rules
RANDOMNESS_SCORE = 2.0
MIN_STAYING_TIME = 15
STAYING_RANGE = 100
FRACTION_PAR_GOERS = 0.15

class Agent:
    def __init__(self, agent_id, max_walking_dist, pubs):
        self.agent_id = agent_id
        self.section = None
        self.pubs_list = np.zeros(len(pubs))
        self.pubs_since_last = 0
        
        self.leaving_pub_time = np.inf
        self.max_walking_dist = max_walking_dist

        self.tracking = False #Remove?
        ###

        self.state = 0 #0: has not arrived/ has left, 1: without pub, 2: walking, 3: in queue, 4: in pub

        self.active = False

    def tracking_init(self, whether): 
        if whether: 
            self.tracking = True

    def set_bigger_agent_type(self, agent_type):
        self.agent_type = agent_type

    def get_whether_active(self):
        return self.active



    def let_into_pub(self, pub_arriving_at, current_time):
        self.update_state(4, pub_arriving_at)
        if self.active:
            self.visited_pubs[pub_arriving_at.get_index()] = True
        self.pubs_list[pub_arriving_at.get_index()] = 1

    def get_leaving_time(self, time_stamp):
        return time_stamp >= self.leave_time
    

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
                return False

            self.position = pub
        return True
            

    def if_arrive_at_pub(self, time_stamp):
        return self.arrival_time == time_stamp

        

class General_agent(Agent):
    def __init__(self, agent_id, max_walking_dist, pubs):
        super().__init__(agent_id, max_walking_dist, pubs)
        self.position = random.choice(pubs)
        self.w_pop = 0
        self.w_own = 0
        self.d = 0
        self.arrival_time = 0
        self.leave_time = 10 * 60
        self.staying_time_avg = 60
        self.staying_time_std = 10
    def set_values(self, sub_agent_type, agent_dict, finish_time):
        self.w_pop = random.gauss(mu = agent_dict[sub_agent_type]["pop_average"], sigma = agent_dict[sub_agent_type]["pop_std"])
        self.w_own = random.gauss(mu = agent_dict[sub_agent_type]["own_average"], sigma = agent_dict[sub_agent_type]["own_std"])
    
        self.d = random.gauss(mu = agent_dict[sub_agent_type]["d_average"], sigma = agent_dict[sub_agent_type]["d_std"])
        self.arrival_time = min(max(0, int(random.gauss(mu = agent_dict[sub_agent_type]["arrival_average"], sigma = agent_dict[sub_agent_type]["arrival_std"]))), finish_time-2)
        self.leave_time = min(max(self.arrival_time, int(random.gauss(mu = agent_dict[sub_agent_type]["leaves_average"], sigma = agent_dict[sub_agent_type]["leaves_std"]))), finish_time-1)
        self.staying_time_std = int(agent_dict[sub_agent_type]["stay_std"])
        self.staying_time_avg = int(agent_dict[sub_agent_type]["stay_average"])
    
        self.sub_agent_type = sub_agent_type
    def set_section(self, section):
        self.section = section

    def arrive_at_pub(self, pub, time):
        if not isinstance(pub, Pub):
            print(f"Arrive at pub pub is not a pub, its {pub}")
            return False
        if not isinstance(time, int):
            print(f"Time is not int, its {time}")
            return False

        self.let_into_pub(pub, time)
        self.generate_leaving_pub_time(pub, time)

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

    def score_pub(self, pub):
        try:
            popularity_score = pub.get_popularity()
        except: 
            print(f"pub is {pub}")
            return False
        walking_distance = pub.get_distance(self.position)
        section = pub.get_section()
        section_matches = 0
        if section == self.section:
            section_matches = 1
        score = max(0, self.w_pop * popularity_score + self.w_own * section_matches - walking_distance)
    
        return score
    def generate_leaving_pub_time(self, pub, arrival_time):
            """
            Decides when to leave the pub we have just entered
            """
            factor = 0.5 + pub.get_staying()  #######
            time_at_pub = random.gauss(mu = self.staying_time_avg, sigma = self.staying_time_std) * factor
            time_at_pub = max(5, time_at_pub)
            self.leaving_pub_time = arrival_time + time_at_pub


    def get_waiting_time(self, pub, queue_length):
        """Gets info about the queue time"""
        staying_val = MIN_STAYING_TIME + STAYING_RANGE * pub.get_staying()
        waiting_time = (queue_length +1) * (staying_val/ pub.get_capacity())

        return waiting_time


    def stay_in_queue(self, pub, queue_length, timestep):
            """
            Decides whether to enter the queue at a pub we have just arrived at
            """
            score = self.score_pub(pub)


            waiting_time = self.get_waiting_time(pub, queue_length)
    
    
            if waiting_time < self.d:
                return True
            return False
    
    
            
    def deciding_and_starting_walking(self, pubs, pubs_opened, time_stamp, model):
        """
        Decides what pub to move to and starts walking
        """
        which_pub = self.decide_which_pub(pubs_opened)
        if which_pub is None:
            return None
        distance_to_pub = self.position.get_distance(which_pub)
        self.arrival_time = time_stamp + distance_to_pub
        self.update_state(2, which_pub)
        return which_pub


class Par_agents(Agent, Rules):
    def __init__(self, agent_id, max_walking_dist, pubs, start = 0, drinkspeed = 15):
        Agent.__init__(self, agent_id, max_walking_dist, pubs)
        Rules.__init__(self, 5, 10)
        self.position = pubs[start]
        self.drink_speed = drinkspeed

        # visited pubs by True/False
        self.visited_pubs = np.zeros(len(pubs),dtype=bool)

        # the visitors and queue lengths which have been counted by the agent
        # -1 means the agent does not know. It will be updated once leaving the pub
        self.visitors   = -np.ones(len(pubs),dtype=int)

        self.queues = []
        for pub in pubs:
            self.queues.append([0, -1])

        self.active = True


        self.leave_time = 60 * 10
        self.arrival_time = 0

        self.get_rules_rand(agent_id)   
        self.currently_active_rule = []

    def get_pubs_so_far(self):
        return [i for i, val in enumerate(self.visited_pubs) if val]
        
    def generate_leaving_pub_time(self, pub, current_time):
        self.leaving_pub_time = current_time + 15
    
    def get_rules_rand(self, agent_id):
        self.rules = self.randomize_rules() 
            
    def arrive_at_pub(self, pub, arrive_time):
        """
        This function should be run when arriving at a pub. It checks if there is a queue or not
        and it will place itself in the queue or inside depending on that information
        """
        is_pub_open = pub.get_is_pub_open(arrive_time)
        if is_pub_open:
            self.let_into_pub(pub, arrive_time)
            self.generate_leaving_pub_time(pub, arrive_time)

    def finished_par(self, current_time):
        self.leaving_pub_time = current_time + 1

    def deciding_and_starting_walking(self, pubs, pubs_opened, timestamp, model):
        #if self.state != 1:
        #    print(f"Here type is {self.state}")
        rand = random.randint(1, 100)
        for rule in self.rules:
            result_from_rule = rule(self, pubs)
            print(f"Results from rules {result_from_rule}")
            if result_from_rule: 
                #self.currently_active_rule = rule
                self.currently_active_rule = result_from_rule
                #print(f"Currently active rule is {self.currently_active_rule}")
                break
                if result_from_rule == pubs[3]:
                    print("HEHE")
        if len(self.currently_active_rule) == 0:
            print("somethign it wrong")
            return None

        next_pub = self.currently_active_rule[0]
        #print(f"Next pub is {next_pub}")

        distance_to_pub = self.position.get_distance(next_pub)
        self.arrival_time = timestamp + distance_to_pub
        self.update_state(2, next_pub)

        if not isinstance(next_pub, Pub):
            print(f"Next pub is not a pub, its {next_pub}")
            return False

        return next_pub

    def set_queue_length(self, pub, queue_length, time_step):
        self.queues[pub.get_index()] = [time_step, queue_length]


    def stay_in_queue(self, pub, queue_length, timestep):
        """
        Decides whether to enter the queue at a pub we have just arrived at
        """
        #score = self.score_pub(pub)
    
        #waiting_time = self.get_waiting_time(pub, queue_length)
        
        
        return self.currently_active_rule[1](self, pub, queue_length, timestep)
        


        
        