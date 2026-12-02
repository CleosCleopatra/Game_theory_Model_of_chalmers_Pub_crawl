
'''The agent class should probably inherit the rules class.'''

class Rules():
    '''The class defines a set of rules and the priority order in which they are followed. The naming of rules shall follow the format "rule_" + "name of rule".'''
    def __init__(self, actions, max_rules):
        '''Initializes the class with a list of actions and a maximum number of rules.'''
        self.available_actions = actions
        self.priority_list = []
        self.max_rules = max_rules

    def find_rules(self):
        '''Finds methods starting with 'rule_' in the class and returns their names in a list.'''
        class_type = type(self)
        return [method for method in dir(class_type) if callable(getattr(class_type, method)) and method.startswith('rule_')]


    def set_priority():
        '''Determines the order of rules in the priority list.'''
        ...

    def randomize_rules():
        '''Fills the priority list with randomly selected rules.'''
        ...

    def get_rules():
        '''Identifies the available rules and returns their function names in a list.'''
        ...

    def rule_XX():
        ...
    def rule_XY():
        ...

if __name__=='__main__':
    print(Rules('banan', 5).find_rules())