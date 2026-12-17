



class Pubs():
    def __init__(self):
        self._dict = {'queue': [],
                      'capacity': 0,
                      'inhabitants': []
                      }

    def set_value(self, value_name, value):
        self._dict[f'{value_name}'] = value

    def get_value(self, value_name):
        return self._dict[f'{value_name}']

    def action_let_in(self, agent):
        for idx in range(self.get_value('capacity')-len(self.get_value('inhabitants'))):
            self._dict['inhabitants'].append(self.get_value('queue')[idx])
            self.action_remove_from_q(self._dict['queue'][idx])

    def action_let_out(self, agent):
        ...

    def action_add2q(self, agent):
        ...

    def action_remove_from_q(pub, agent):
        pub._dict['queue'].remove(agent._dict['agent_id'])
