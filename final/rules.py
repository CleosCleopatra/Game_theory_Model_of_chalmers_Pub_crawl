import random
import numpy as np
class Rules():
    '''The class defines a set of rules and the priority order in which they are followed. The naming of rules shall follow the format "rule_" + "name of rule".'''
    def __init__(self, actions, max_rules):
        '''Initializes the class with a list of actions and a maximum number of rules.'''
        self.available_actions = actions        
        self.max_rules = max_rules
        self.priority_list = []
        self.randomize_rules()

    def get_rules(self):
        '''Finds methods starting with 'rule_' in the class and returns their names in a list.'''
        class_type = type(self)
        return [method for method in dir(class_type) if callable(getattr(class_type, method)) and method.startswith('rule_')]

    def call_rule(self, function_name):
        self.__getattribute__(function_name)


    def set_priority(self, rules_list):
        '''Determines the order of rules in the priority list from a list.'''
        self.priority_list = rules_list

    def randomize_rules(self):
        '''Fills the priority list with randomly selected rules.'''
        possible_rules = self.get_rules()
        return self.set_priority(random.sample(possible_rules, k=np.min((self.max_rules, len(possible_rules)))))


    

    def rule_order_2(self, agent, pubs): 
        pubs_so_far = agent.get_pubs_so_far()
        state = agent.get_state()
        order = [3,14,17,16,4,8,2,9,15,12,6,13,5,18,10,11,7,1,0]
        if state[0] == 1 and 0<= len(pubs_so_far) < len(order):
            return [pubs[order[len(pubs_so_far)]], self.rule_always_enter_queue]

        print(f"2 false, state is {state[0]} and len is {len(pubs_so_far)}")
        return False

    def rule_order_3(self, agent, pubs): 
            pubs_so_far = agent.get_pubs_so_far()
            state = agent.get_state()
            order = [3,14,16,6,2,17,18,11,10,12,13,5,8,15,4,7,9,0,1]
            if state[0] == 1 and 0<= len(pubs_so_far) < len(order):
                return [pubs[order[len(pubs_so_far)]], self.rule_always_enter_queue]
            return False

    def rule_order_4(self, agent, pubs): 
        pubs_so_far = agent.get_pubs_so_far()
        state = agent.get_state()
        order = [3,17,16,14,4,5,8,2,13,15,12,18,11,6,10,7,1,0,9]
        if state[0] == 1 and 0<= len(pubs_so_far) < len(order):
            return [pubs[order[len(pubs_so_far)]], self.rule_always_enter_queue]
        return False

    def rule_order_5(self, agent, pubs): 
        pubs_so_far = agent.get_pubs_so_far()
        state = agent.get_state()
        # Long-queue pubs right as they open (only Par agents wait outside a pub
        # that is not open yet): Kajsabaren 17:13, Hubben 17:31, Café Bulten 18:00,
        # Zaloonen 19:00. Then Basen next door, the 12:an round trip once its
        # queue is gone (~20:00), and the pubs open until 03:00 last.
        order = [6, 7, 18, 16, 11, 10, 3, 2, 14, 4, 5, 8, 17, 13, 12, 15, 9, 0, 1]

        if state[0] == 1 and 0<= len(pubs_so_far) < len(order):
            return [pubs[order[len(pubs_so_far)]], self.rule_always_enter_queue]
        return False

        

    def rule_start_at_lindholmen(self, agent, pubs):
        pubs_so_far = agent.get_pubs_so_far()
        state = agent.get_state()
        #print(f"Len is {len(pubs_so_far)}, state is {state[0]}")
        if len(pubs_so_far) == 0 and state[0] == 1:
            print("got here")
            return [pubs[3], self.rule_always_enter_queue] 
        else: 
            return False

    def rule_always_enter_queue(self, agent, pubs, queue_length, time_step):
        agent.set_queue_length(pubs, queue_length, time_step)
        return True #1 = enter queueu, 0 = do not enter queue

    def rule_order_test(self, agent, pubs):
        pubs_so_far = agent.get_pubs_so_far()
        state = agent.get_state()
        order = [17,14,16,2,4,8,5,13,15,11,18,7,6,10,12,0,1,9]
        if state[0] == 1 and 1<= len(pubs_so_far) < len(order):
            return [pubs[order[len(pubs_so_far) - 1]], self.rule_always_enter_queue]
        print("Already ehre the fail starts")
        return False

if __name__=='__main__':
    x = Rules('banan', 5)
    print(x.__getattribute__('get_rules')())
    print(x.priority_list)
