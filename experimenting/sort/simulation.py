
from model import*

timesteps = 600

pubcrawl = PubModel.__init__()
for i in range(timesteps):
    pubcrawl.update_agents()
    pubcrawl.update_pubs()