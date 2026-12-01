# I think this file should maybe have a better name 
import numpy as np

class Optimal_agent:
    def __init__(self, pubs, state=0, start=0):
        self.state = state
        self.position = start
        self.pubs_arr = np.zeros(len(pubs))

    def next_choice(self):
        pass