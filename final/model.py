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
    """
    def moving_people_between(self, id, from_list, to_list, state, pub):
        #["not arrived","without pub","walking","in queue","in pub"]

        to_list.append(id)
        from_list.remove(id)
        id.update_state(state, pub)
    
    """

    def step(self, rng):
        pubs = {0: [], 1: [], 2: [], 3: [], 4: [], 5: [], 6: [], 7:[], 8: [], 9: [], 10: [], 11: [], 12: [], 13: [], 14: [], 15:[], 16:[], 17:[], 18:[]}
        for i in range(18):
            pubs[i] = [0,0]
        for agent in self.agents: 
            state, pub = agent.action()
            if pub is not None: 
                pubs[pub][state]+=1
        
        for pub in self.pubs:
            pub.update(pubs)
        self.pubs_open()
        self.pubs_close()


    def pubs_open(self):
        for pub in list(self.pubs_not_yet_open):
            open = pub.get_opening(self.time)
            if open:
                self.pubs_not_yet_open.remove(pub)
                self.pubs_opened.append(pub)
                self.pubs[pub]["open"] = True
                pub.open_pub()
        """
        Pubs that are supposed to be opened are opened and initalised
        """

    def pubs_close(self): 
        for pub in list(self.pubs_opened): 
            close = pub.get_closing(self.time)
            if close:
                self.pubs_opened.remove(pub)
                self.pubs[pub]["open"] = False
                pub.close_pub()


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