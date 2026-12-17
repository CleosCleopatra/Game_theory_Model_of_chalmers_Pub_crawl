"""
Copy of agent_class.py where Par_agents use the strategies in
rules_class_dont_run.py. Imported by model_class_dont_run.py.
"""
import numpy as np
from pub2 import Pub
import random
from rules_class_dont_run import Rules, DRINK_TIME, RENEGE_CHECK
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
    def __init__(self, agent_id, max_walking_dist, pubs, strategy=None, finish_time=600, prior=None, drinkspeed=DRINK_TIME):
        """
        strategy: one of rules_class_dont_run.STRATEGY_NAMES, or None for a random one.
        prior:    build_public_prior(pubs, finish_time), shared by all Par agents.
        A Par agent only knows what a player knows (see rules_class_dont_run.py).
        """
        Agent.__init__(self, agent_id, max_walking_dist, pubs)
        Rules.__init__(self, 5, 10)
        self.drink_speed = drinkspeed

        # pubs that count for Par (inside for the full 15 minutes)
        self.visited_pubs = np.zeros(len(pubs), dtype=bool)
        self.in_pub = None            # (pub id, minute we got in) while inside

        # [minute seen, queue length] per pub, -1 = never seen
        self.queues = []
        for pub in pubs:
            self.queues.append([0, -1])

        self.active = True

        self.leave_time = finish_time
        self.arrival_time = 0
        self.queue_start = 0
        self.queue_ahead = 0          # groups ahead of us when we joined the queue
        self.par_finished_at = None   # minute we finished the last pub, if we made Par

        start = self.setup_strategy(strategy, pubs, finish_time, prior)
        self.position = pubs[start]
        self.currently_active_rule = []

    def get_pubs_so_far(self):
        return [i for i, val in enumerate(self.visited_pubs) if val]

    def let_into_pub(self, pub_arriving_at, current_time):
        """Inside, but the pub only counts once the 15 minutes are done (settle_visit)."""
        self.update_state(4, pub_arriving_at)
        self.pubs_list[pub_arriving_at.get_index()] = 1
        self.in_pub = (pub_arriving_at.get_index(), current_time)

    def settle_visit(self, t):
        """Called when we are out of the pub again: did the visit count?
        (Thrown out at closing before 15 minutes = it does not count.)"""
        if self.in_pub is None:
            return
        j, entered = self.in_pub
        self.in_pub = None
        if t >= entered + self.drink_speed:
            self.visited_pubs[j] = True
            if self.visited_pubs.all() and self.par_finished_at is None:
                self.par_finished_at = entered + self.drink_speed

    def generate_leaving_pub_time(self, pub, current_time):
        self.leaving_pub_time = current_time + self.drink_speed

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
        self.settle_visit(timestamp)
        if self.visited_pubs.all():
            self.leave_time = timestamp + 1   # Par done: go home
            return None

        self.currently_active_rule = []
        for rule in self.rules:
            result_from_rule = rule(self, pubs, timestamp)
            if result_from_rule:
                self.currently_active_rule = result_from_rule
                break
        if not self.currently_active_rule:
            result_from_rule = self.fallback_choice(pubs, timestamp)
            if not result_from_rule:
                self.leave_time = timestamp + 1   # no pub left that we can make: go home
                return None
            self.currently_active_rule = result_from_rule

        next_pub = self.currently_active_rule[0]
        if not isinstance(next_pub, Pub):
            print(f"Next pub is not a pub, its {next_pub}")
            return False

        distance_to_pub = self.position.get_distance(next_pub)
        self.arrival_time = timestamp + distance_to_pub
        self.update_state(2, next_pub)
        return next_pub

    def stay_in_queue(self, pub, queue_length, timestep):
        """
        Decides whether to enter the queue at a pub we have just arrived at
        """
        join = self.currently_active_rule[1](self, pub, queue_length, timestep)
        if join:
            self.queue_ahead = int(queue_length)
        else:
            self.skipped[pub.get_index()] = timestep
        return join

    def join_door_queue(self, pub, timestep):
        """Arrived before the pub opens: wait at the door (the queue) or not."""
        if self.wait_at_door(pub, timestep):
            self.queue_ahead = pub.get_queue()
            return True
        return False

    def admitted(self, pub, timestep):
        """Let in from the queue: learn how long the wait really was."""
        waited = timestep - max(self.queue_start, pub.opening_time)
        self.observe_wait(pub, self.queue_ahead, waited)

    def wants_to_leave_queue(self, pub, place, timestep):
        """Called by the model every minute we stand in a queue (place = groups ahead)."""
        if timestep - self.last_renege_check < RENEGE_CHECK:
            return False
        self.last_renege_check = timestep
        leave = self.renege_rule(self, pub, place, timestep)
        if leave:
            self.skipped[pub.get_index()] = timestep
        return leave
