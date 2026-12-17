from agent import *

class ActiveAgent(Agent,Rules):
    def __init__(self, agent_id, pubs, section):
        Agent.__init__(agent_id, pubs, section)

        Rules.__init__()


    def make_decision(walktimes):
        
class active_agent:
    def __init__(self):
        self.arrival_time = self.choose_arrival_time()
        self.position = self.get_start_point()
