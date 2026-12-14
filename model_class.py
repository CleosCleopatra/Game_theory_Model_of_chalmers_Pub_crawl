from pub2 import *
from agent_class import *
import numpy as np
import math
# The numpy array containing the walktimes between pubs
# Use walktimes[current_pub,destination_pub] to find the number
walktimes = np.loadtxt("./walktimes.csv",dtype=int,delimiter=",")
MAX_WALKING_DIST  = 30
NUM_AGENTS = 300 # 1500 students (each agent is 5 students)
FRACTION_PAR_GOERS = 0.08

class Model:
    def __init__(self, our_agents_strategy, finish_time, num_agents, section_fractions, agent_types, walktimes, pubs, rng):
        """
        Here we do all initalisations, both for the model
        as a whole an for the individual agents
        """
        #agents
        self.agents = [] #List of all agents
        self.agents_at_pub_crawl = [] 
        self.agents_not_arrived = []
        self.agents_without_pub = []
        self.agents_moving = []
        self.agents_who_have_left = []
        self.agents_in_queue = []
        self.agents_inside_pubs = []

        #pubs
        self.num_pubs = len(pubs)
        self.pubs = []
        self.pubs_opened = []
        self.pubs_not_yet_open = []
        self.dict_pub_to_id = {} #constuct in initalisation
        self.pubs_dict = pubs

        self.time = 0 #minutes after 17:00
        self.finish_time = finish_time
        self.walktimes = walktimes

        self.create_pubs()
        self.create_agents(FRACTION_PAR_GOERS, num_agents, section_fractions, agent_types, walktimes, self.pubs, rng)
        self.create_our_agent()

        print("initalisation done")

    ##Initialisation##
    def create_our_agent(self):
        """
        Creating our agent
        """

    def create_passive_agents(self, num_passive_agents, section_fractions, subagent_types, walktimes, pubs, rng):
        for i in range(num_passive_agents):      
            agent = General_agent(i, MAX_WALKING_DIST, pubs)
            self.agents.append(agent)
        
        agents_without_section = self.agents.copy()
        
        last_section = list(section_fractions.keys())[-1]
        last_type = list(subagent_types.keys())[-1]
        
        for section in section_fractions.keys():
            section_fraction = section_fractions[section]
            if section == last_section:
                students_from_section =agents_without_section
            else:
                section_tot_numb = math.floor(section_fraction * num_passive_agents)
                students_from_section = random.sample(agents_without_section, section_tot_numb)
        
            for student in list(students_from_section):
                agents_without_section.remove(student)
                student.set_section(section)
        
        agents_without_type = self.agents.copy()
        for agent_type in subagent_types.keys():
            agent_fraction = subagent_types[agent_type]["share"]
            if agent_type == last_type:
                students_of_agent_type = agents_without_type
            else:
                agent_tot_num = math.floor(agent_fraction * num_passive_agents)
                students_of_agent_type = random.sample(agents_without_type, agent_tot_num)
        
            for student in list(students_of_agent_type):
                agents_without_type.remove(student)
                student.set_values(agent_type, subagent_types, self.finish_time)

        


    def create_active_agents(self, num_active, pubs, last_id):

        range_to = last_id + num_active 

        for i in range(last_id, range_to):     
            agent = Par_agents(i, MAX_WALKING_DIST, pubs)
            self.agents.append(agent)



    def create_agents(self, fraction_par_goers, num_agents, section_fractions, agent_types, walktimes, pubs, rng):
        """initalise all agents and add them 
        to the list of agents
        """
        num_passive_agents = int(num_agents * (1 - fraction_par_goers))
        num_active_agents = num_agents - num_passive_agents

        self.create_passive_agents(num_passive_agents, section_fractions, agent_types, walktimes, pubs, rng)
        self.create_active_agents(num_active_agents, pubs, num_passive_agents)

        self.agents_not_arrived = self.agents.copy()
        
        self.to_track = self.agents[-1]
        self.to_track.tracking_init(True)

        print("agents created")

    def create_pubs(self):
            """
            Initalises all pubs and add them to the 
            list of pubs
            """
            for pub in self.pubs_dict.keys():
                pub_initalised = Pub(pub, self.pubs_dict[pub], walktimes)
                self.pubs.append(pub_initalised)
    
            self.pubs_not_yet_open = self.pubs.copy()
    
    
            print("pubs created")

    ##Append and remove##
    def moving_people_between(self, id, from_list, to_list, state, pub):
        #["not arrived","without pub","walking","in queue","in pub"]

        to_list.append(id)
        from_list.remove(id)
        id.update_state(state, pub)

    def step(self, rng):
        self.agents_leave_pub()
        self.agents_leave_pubcrawl()
        self.pubs_close()
        self.agents_arrive_at_pubcrawl()
        self.pubs_open()
        self.agents_choosing(rng)
        self.our_agents_choosing()
        self.queue_moves()               # free spots go to the queue first
        self.agents_arrive_at_pub(rng)   # so newcomers can't walk past it
        for pub in self.pubs:
            name = pub.get_name()
            num_queueing = pub.get_queue()
            num_inside = len(pub.whose_inside())
            num_walking_towards = pub.get_walking_towards()
            self.agents_in_pubs[name]["queueing"].append(num_queueing)
            self.agents_in_pubs[name]["inside"].append(num_inside)
            self.agents_in_pubs[name]["walking_towards"].append(num_walking_towards)
        state, pos = self.to_track.get_state()
        self.track_state.append(state)
        self.track_pub.append(pos.get_index() if state in (2,3,4) else np.nan)

        for i, a in enumerate(self.agents):
            self.state_log[self.time, i] = a.state
            if a.state in (2,3,4):
                self.pub_log[self.time, i] = a.position.get_index()


    ##Steps##
    def our_agents_choosing(self):
        """
        Our agent choosing
        """

    def agents_leave_pub(self):
        for pub in self.pubs:
            people_inside = pub.whose_inside()
            for people in people_inside:
                if_leaving = people.get_leaving_pub(self.time)
                if if_leaving:
                    pub.remove_agent(people)
                    self.moving_people_between(people, self.agents_inside_pubs, self.agents_without_pub, 1, None)

    def agents_leave_pubcrawl(self):
        
        for agent in list(self.agents_at_pub_crawl):
            if agent.get_leaving_time(self.time):
                self.agents_who_have_left.append(agent)
                self.agents_at_pub_crawl.remove(agent)
                state, pub = agent.get_state()
                agent.update_state(0, None)
                if state == 1:
                    self.agents_without_pub.remove(agent)
                elif state == 2:
                    self.agents_moving.remove(agent)
                    pub.update_walking_towards(-1)
                elif state == 3:
                    pub.remove_from_queue(agent)
                    self.agents_in_queue.remove(agent)
                else:
                    pub.remove_agent(agent)
                    self.agents_inside_pubs.remove(agent)


    def pubs_close(self):
        for pub in self.pubs:
            if_closing = pub.get_closing(self.time)
            if if_closing:
                if pub in self.pubs_opened:
                    self.pubs_opened.remove(pub)  # closed pubs can no longer be chosen
                people_in_pub_and_queue = pub.close()
                for people in people_in_pub_and_queue:

                    self.agents_without_pub.append(people)
                    people.update_state(1, None)
                    try:
                        self.agents_in_queue.remove(people)
                    except: 
                        self.agents_inside_pubs.remove(people)

    def agents_arrive_at_pubcrawl(self):
        for agent in list(self.agents_not_arrived): 
            
            arriving = agent.get_arrival_time(self.time)

            if arriving:
                self.moving_people_between(agent, self.agents_not_arrived, self.agents_at_pub_crawl, 1, None)
                self.agents_without_pub.append(agent)

    def agents_arrive_at_pub(self, rng):
        queue_list = np.zeros(self.num_pubs)
        empty_list = np.zeros(self.num_pubs)
        for pub in self.pubs:
            queue = pub.get_queue()
            empty = pub.get_num_empty_spots() #Checks num of empty spots inside

            id = pub.get_index()
            empty_list[id] = empty
            queue_list[id] = queue
        for agent in list(self.agents_moving):
            if_arriving_at_pub = agent.if_arrive_at_pub(self.time)
            if if_arriving_at_pub:
                _, pub_arriving_at = agent.get_state()
                id_pub_arriving_at = pub_arriving_at.get_index()
                num_empty = empty_list[id_pub_arriving_at]
                pub_arriving_at.update_walking_towards(-1)
                self.agents_moving.remove(agent)
                if num_empty > 0:
                    # Enter: the pub must know about the agent, and the agent needs a leaving time
                    self.waits.append((id_pub_arriving_at, self.time, 0))
                    pub_arriving_at.add_agent_to_inside(agent)
                    agent.arrive_at_pub(pub_arriving_at, self.time)
                    self.agents_inside_pubs.append(agent)
                    empty_list[id_pub_arriving_at] -= 1

                elif pub_arriving_at.is_open and agent.stay_in_queue(pub_arriving_at, queue_list[id_pub_arriving_at], self.time):
                    self.agents_in_queue.append(agent)
                    agent.update_state(3, pub_arriving_at)
                    pub_arriving_at.add_agent_to_queue(agent)
                    queue_list[id_pub_arriving_at] += 1
                    agent.queue_start = self.time

                else:
                    # Queue too long (or pub closed while walking): pick a new pub next step
                    self.agents_without_pub.append(agent)
                    agent.update_state(1, None)


    def queue_moves(self):
        for pub in self.pubs:
            let_inside = pub.move_queue() #returns list of who has been let inside
            for agent in list(let_inside): 
                self.agents_in_queue.remove(agent)
                self.agents_inside_pubs.append(agent)
                agent.arrive_at_pub(pub, self.time)
                self.waits.append((pub.get_index(), self.time, self.time - agent.queue_start))

    def pubs_open(self):
        for pub in list(self.pubs_not_yet_open):
            open = pub.get_opening(self.time)
            if open:
                self.pubs_not_yet_open.remove(pub)
                self.pubs_opened.append(pub)
                pub.open_pub()
        """
        Pubs that are supposed to be opened are opened and initalised
        """

    def agents_choosing(self, rng):
        """
        remove them from moving list and add them to without list, change their state
        """
        for agent in list(self.agents_without_pub):
            pub_walking_towards = agent.deciding_and_starting_walking(self.pubs, self.pubs_opened, self.time, self)
            if pub_walking_towards is None:
                continue  # no open, unvisited pub right now: wait
            if not isinstance(pub_walking_towards, Pub):
                print(f"Here the pub is {pub_walking_towards}")
                return False

            self.moving_people_between(agent, self.agents_without_pub, self.agents_moving, 2, pub_walking_towards)
            pub_walking_towards.update_walking_towards(1)

    def collect_data_init(self):
        """
        Initalises data collection
        """

    def collect_data(self, step):
        """
        Collects data at each step
        """    

    def run(self, rng):
        """
        runs the code
        """
        self.state_log = np.zeros((self.finish_time, len(self.agents)), dtype=int)
        self.pub_log = np.full((self.finish_time, len(self.agents)), -1)
        self.waits = []


        self.track_state = []
        self.track_pub = []
        self.agents_without_pub_list = []
        self.agents_at_home = []
        self.agents_in_pubs = {}
        for pub in self.pubs:
            self.agents_in_pubs[pub.get_name()] = {"queueing": [], "inside": [], "walking_towards": []}

        self.first_agents_state = []
        self.first_agents_pub = []
        while self.time < self.finish_time: #and test_run_still:
            self.step(rng)

            num_agents_list = len(self.agents)
            num_agents_combined = len(self.agents_at_pub_crawl) + len(self.agents_not_arrived) + len(self.agents_who_have_left)
            num_agents_at_pubcrawl = len(self.agents_without_pub) + len(self.agents_moving) + len(self.agents_in_queue) + len(self.agents_inside_pubs)

            """
            if num_agents_list != NUM_AGENTS:
                print("Wrong num of agents")
            if NUM_AGENTS != num_agents_combined:
                print("Wrong num agents combined")
            if num_agents_at_pubcrawl != len(self.agents_at_pub_crawl):
                print(f"agents without pub: {len(self.agents_without_pub)}, agents_moving: {len(self.agents_moving)}, agents in queue: {len(self.agents_in_queue)}, in pubs {len(self.agents_inside_pubs)}, at pub crawl: {len(self.agents_at_pub_crawl)}")
            """
            self.time += 1


        return self.agents_in_pubs, self.track_state, self.track_pub, self.state_log, self.pub_log, self.waits