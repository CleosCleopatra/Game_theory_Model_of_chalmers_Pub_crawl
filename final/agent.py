import numpy as np
import random



class Agent:
    def __init__(self, agent_id, pubs, section):
        # agent_id is unique int identifier
        # pubs is passes to give information to the agent 

        self.id = agent_id                      
        self.pubs_list = np.zeros(len(pubs))    # note a 0 if pub has not been visited, and 1 if it has been visited
        self.state = 0                          #0: has not arrived/ has left, 1: without pub, 2: walking, 3: in queue, 4: in pub
        self.section = section                  # string value to denote section. Or NA if no section

    def action_leave_pub():
        self.state = 

    def action_enter_pub(self):
        self.state = 4
        self.pubs_list

