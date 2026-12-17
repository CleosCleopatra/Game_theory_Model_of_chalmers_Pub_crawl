# I think this file should maybe have a better name 
import numpy as np

class Optimal_agent:
    def __init__(self, pubs, state=0, start=0, drinkspeed = 15):
        self.state = state
        self.pos = start
        self.state_time = 0
        self.drinkspeed = drinkspeed

        # visited pubs by True/False
        self.visited_pubs = np.zeros(len(pubs),dtype=bool)

        # the visitors and queue lengths which have been counted by the agent
        # -1 means the agent does not know. It will be updated once leaving the pub
        self.visitors   = -np.ones(len(pubs),dtype=int)
        self.queues     = -np.ones_like(self.visitors)

    def arrive(self, pubs, TODO_pub_counts, TODO_queue_lengths):
        """
        This function should be run when arriving at a pub. It checks if there is a queue or not
        and it will place itself in the queue or inside depending on that information
        """

        # Update current position
        self.pos = self.next_pos

        # check if there will be queue or not 
        if TODO_queue_lengths[self.pos] != 0:
            self.state = 3
            self.state_time = TODO_queue_lengths

        else:
            self.state = 4
            self.state_time = self.drinkspeed


    def leave(self, TODO_pub_counts, TODO_queue_lengths, walktimes):
        """
        Can only use information from current pub and past pubs
        """

        # update internal visitor count by the global variables
        self.visitors[self.pos] = TODO_pub_counts[self.pos]
        self.queues[self.pos]   = TODO_queue_lengths[self.pos]

        # update array to mark this pub as visited
        self.visited_pubs[self.pos] = True


        """
        Our strategy to decide the next pub will be below with a lot of if and else statements
        """


        if True:
            # PLACEHOLDER set next position to next pub
            self.next_pos = self.pos + 1


        # update state to walking and time to next pub
        self.state = 3
        self.state_time = walktimes[self.pos,self.next_pos]


    def update(self):
        """ 
        This should be run every time interval to check if it is done with its current activity
        For example, state_time will be set to 15 when it starts a queue, and it will go down 1 each
        time interval. It can also be set equal to the walking time
        """

        if self.state_time == 0:
            # Check what current state is and act accordingly
            pass
        else:
            self.state_time -= 1