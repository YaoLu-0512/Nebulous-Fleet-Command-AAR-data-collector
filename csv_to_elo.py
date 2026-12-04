import pandas as pd
import numpy as np
from pathlib import Path


class Player:
    def __init__(self,playerid:int):
        self.elo = 1500
        self.id = playerid
        self.games_recorded = 0

    def get_odds(self,other: Player) -> int: #estimated probabiltiy of self winning:
        global scale_factor
        E_a = 1/(1+(10**((self.elo - other.elo)/scale_factor)))
        return E_a

    def update(self,outcome):
        pass
        


def parse_id(id_chain: str) -> list: 
    ids = id_chain.split(';')
    return list(map(int, ids))

file_path1 = Path(__file__).resolve().parent / "matches_flat.csv"
file_path2 = Path(__file__).resolve().parent / "player_stats.csv"
#df_matches = pd.read_csv(file_path)
df_players = pd.read_csv(file_path2)

#print(df_matches)

'''
retime = 0
for row in df.itertuples():
    print(row)
'''

players_dict = {} #key is playerID
players_name2key = {}

scale_factor = 400