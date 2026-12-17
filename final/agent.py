import numpy as np
import random



class Agent:
    def __init__(self, agent_id, pubs, section):
        # agent_id is unique int identifier
        # pubs is passes to give information to the agent 

        self.id = agent_id                      
        self.pubs_list = np.zeros(len(pubs))    # note a 0 if pub has not been visited, and 1 if it has been visited
        self.state = 0                          #0: has not arrived, 1: without pub, 2: walking, 3: in queue, 4: in pub, 5: has left
        self.position = None

        self.pubs_since_last = 0 #pubs they have said no to
        self.max_walking_dist = max_walking_dist 

        self.arrive_to_pub_time = None




    def choose_action_not_arrived(self, time_step):
        if time_step == self.arrival_time:
            self.state = 1

    def choose_action_without_pub(self):
        #Handles in active or passive

    def choose_action_walking(self):


    def action_leave_pub(self):
        self.state = 1
        self.position = None

    def action_leave_pubcrawl(self):
        self.state = 5
        self.position = None

    def action_arrive_at_pubcrawl(self):
        self.state = 1


    def action_enter_pub(self, pub):
        self.state = 4
        self.position = pub

    def action_enter_queue(self, pub):
        self.state = 3
        self.position = pub

