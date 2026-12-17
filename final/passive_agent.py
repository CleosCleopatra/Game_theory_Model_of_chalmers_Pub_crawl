from agent import *

class PassiveAgent(Agent):
    def __init__(self, agent_id, pubs, section, a, b, c, d):
        super().__init__(agent_id, pubs, section)
        self.a,self.b,self.c,self.d = a,b,c,d


    def make_decision(walktimes,pop_scores):
        # 