class Pub:

    def __init__(self, pub_id, pub_data):

        """
        Initialize one pub with its static properties.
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

        # Dynamic attributes
        self.is_open = False
        self.agents_inside = []
        self.queue = []
        self.number_inside = 0
        self.queue_length = 0

    def open_pub(self):

        """Open the pub."""

        pass

    def close_pub(self):

        """Close the pub and remove all agents."""

        pass

    def add_to_queue(self, agent):

        """Add an arriving agent to the queue."""

        pass

    def remove_from_queue(self, agent):

        """Remove an agent from the queue."""

        pass

    def admit_agents(self):

        """Admit agents from the queue if capacity is available."""

        pass

    def remove_agent(self, agent):

        """Remove an agent from inside the pub."""

        pass

    def update_counts(self):

        """Update the number of people inside and in the queue."""

        pass

    def get_queue_length(self):

        """Return the current queue length."""

        pass

    def get_number_inside(self):

        """Return the current number of people inside."""

        pass

    def get_available_capacity(self):

        """Return the remaining capacity."""

        pass