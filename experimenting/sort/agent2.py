import numpy as np
import random

from rules import*

class Agent:
    def __init__(self, agent_id, max_walking_dist, pubs):
        self._dict = {
            'agent_id': agent_id,
            'section': None,
            'pubs_list': np.zeros(len(pubs)),
            'pubs_since_last': 0,
            'max_walking_dist': max_walking_dist,
            'position': random.choice(pubs),
            'state': 0 #0: has not arrived/ has left, 1: without pub, 2: walking, 3: in queue, 4: in pub
        }

    def set_value(self, value_name, value):
        self._dict[f'{value_name}'] = value

    def get_value(self, value_name):
        return self._dict[f'{value_name}']

    def action_choose_pub():
        ...

    def action_leave_pub():
        ...

    def action_enter_pub():
        ...

    def action_drink():
        ...

class PassiveAgent(Agent):
    def __init__(self, agent_id, max_walking_dist, pubs, a, b, c, d):
        super().__init__(agent_id, max_walking_dist, pubs)
        self._dict.update({'a': a, 'b': b, 'c': c, 'd': d})


class ActiveAgent(Agent):
    def __init__(self, agent_id, max_walking_dist, pubs):
        super().__init__(agent_id, max_walking_dist, pubs)
        self._dict.update({'strategy': Rules.randomize_rules()})
    ...

if __name__ == '__main__':
    x = PassiveAgent(5, 10, ['Focus', 'Gasquen'], 1, 2, 3, 4)
    print(x._dict)