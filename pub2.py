"""
One pub of the pubcrawl simulation.

Method names follow pubcrawl_model.py. The Pub owns its own lists
(inside, queue) and opening/closing. Agent states stay in the model.

"""

class Pub:

    def __init__(self, pub_id, pub_data, walktimes=None):
        """
        pub_id:    index of the pub (same index as in the walktimes matrix)
        pub_data:  one entry of the pubs dict
        walktimes: walktimes matrix from the model (needed for get_distance)
        """
        # Static attributes
        self.id = pub_id
        self.name = pub_data["name"]
        self.program = pub_data["program"]
        self.capacity = pub_data["capacity"]
        self.opening_time = pub_data["open"]
        self.closing_time = pub_data["close"]
        self.popularity = pub_data["popularity"]
        self.staying_score = pub_data["staying"]
        self.walktimes = walktimes

        ###
        self.walking_towards = 0
        ###

        # Dynamic attributes
        self.is_open = False
        self.agents_inside = []
        #self.queue = deque() #I dont think it has to be a deque since we are only ever adding people to the end of the queue and removing them from the start?
        ##
        self.queue = []
        ##
    # opening and closing 

    ##
    def get_index(self):
        return self.id

    def get_is_pub_open(self, time_step):
        if time_step <= self.closing_time and time_step >= self.opening_time:
            return True
        return False

    def get_staying(self):
        return self.staying_score

    def get_capacity(self):
        return self.capacity

    def get_popularity(self):
        return self.popularity

    def get_walking_towards(self):
        return self.walking_towards

    def update_walking_towards(self, num):
        self.walking_towards += num

    def get_name(self):
        return self.name
    ##
    def get_opening(self, time):
        """True in the time step in which the pub opens."""
        return time == self.opening_time

    def get_closing(self, time):
        """True in the time step in which the pub closes."""
        return time == self.closing_time

    def open_pub(self):
        """Open the pub (starts empty)."""
        self.is_open = True
        self.agents_inside = []
        #self.queue = deque()
        self.queue = []

    def close(self):
        """
        Close the pub and empty it.
        Returns everyone who was inside or in the queue.
        """
        removed = list(self.agents_inside) + list(self.queue)
        self.agents_inside = []
        self.queue = []
        self.is_open = False
        return removed

    # inside and queue 

    def add_agent_to_inside(self, agent):
        """Let an agent in. Returns False (nothing happens) if closed or full."""
        if self.get_num_empty_spots() <= 0:
            return False
        self.agents_inside.append(agent)
        return True

    def add_agent_to_queue(self, agent):
        """Add an agent to the queue. Returns False if the pub is closed."""
        if not self.is_open:
            return False
        self.queue.append(agent)
        return True

    def remove_agent(self, agent):
        """Remove an agent from inside (when they leave). Returns True if found."""
        try:
            self.agents_inside.remove(agent)
            return True
        except ValueError:
            return False

    def remove_from_queue(self, agent):
        """Remove an agent from the queue (e.g. gives up). Returns True if found."""
        try:
            self.queue.remove(agent)
            return True
        except ValueError:
            return False

    def move_queue(self):
        """
        Admit agents from the queue while there is space.
        Returns the admitted agents so the model can update their state.
        """
        admitted = []
        while self.queue and self.get_num_empty_spots() > 0:
            agent = self.queue.pop(0)
            self.agents_inside.append(agent)
            admitted.append(agent)
        return admitted

    def whose_inside(self):
        """Copy of the list of agents inside (safe to iterate while agents leave)."""
        return list(self.agents_inside)

    def get_queue(self):
        """Current queue length."""
        return len(self.queue)

    def get_num_empty_spots(self):
        """Free places inside (0 if closed)."""
        if not self.is_open:
            return 0
        return max(self.capacity - len(self.agents_inside), 0)

   
    # neccessary information for agents about pub -> maybe in the wrong file here idk

    def get_popularity(self):
        return self.popularity

    def get_section(self):
        return self.program

    def get_distance(self, position):
        """
        Walking time from position to this pub.
        position can be a Pub, a pub index, or None (not at a pub -> 0).
        """
        if position is None:
            return 0
        if self.walktimes is None:
            raise RuntimeError("Pub was created without a walktimes matrix")
        start = position.id if isinstance(position, Pub) else int(position)
        return int(self.walktimes[start, self.id])

