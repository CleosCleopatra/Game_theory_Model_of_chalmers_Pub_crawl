class active_agent:
    def __init__(self):
        self.arrival_time = self.choose_arrival_time()
        self.position = self.get_start_point()