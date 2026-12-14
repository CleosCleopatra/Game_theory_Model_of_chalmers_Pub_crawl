import numpy as np
import random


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