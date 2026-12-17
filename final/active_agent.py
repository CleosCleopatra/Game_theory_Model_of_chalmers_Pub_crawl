from agent import *

class ActiveAgent(Agent,Rules):
    def __init__(self, agent_id, pubs, section):
        Agent.__init__(agent_id, pubs, section)

        Rules.__init__()


    def make_decision(walktimes):
        