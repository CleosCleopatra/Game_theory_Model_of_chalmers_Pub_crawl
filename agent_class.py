import numpy as np
import random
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

        self.position = random.choice(pubs)
        self.tracking = False #Remove?
        ###

        self.state = 0 #0: has not arrived/ has left, 1: without pub, 2: walking, 3: in queue, 4: in pub

    def tracking_init(self, whether): 
        if whether: 
            self.tracking = True

    def set_bigger_agent_type(self, agent_type):
        self.agent_type = agent_type



    def let_into_pub(self, pub_arriving_at, current_time):
        if pub_arriving_at is None:
            print("1")
        self.update_state(4, pub_arriving_at)
        self.pubs_list[pub_arriving_at.get_index()] = 1
        self.generate_leaving_pub_time(pub_arriving_at, current_time)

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

            self.position = pub
            

    def if_arrive_at_pub(self, time_stamp):
        return self.arrival_time == time_stamp

        

class General_agent(Agent):
    def __init__(self, agent_id, max_walking_dist, pubs):

        super().__init__(agent_id, max_walking_dist, pubs)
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
        self.update_state(2, which_pub)
        return which_pub


