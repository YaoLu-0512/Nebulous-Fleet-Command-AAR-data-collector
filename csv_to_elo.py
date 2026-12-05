import pandas as pd
import numpy as np
from pathlib import Path


class Player:
    def __init__(self,playerid:int):
        self.elo = 1500
        self.id = playerid
        self.games_recorded = 0

    def update(self,outcome: int,expected_outcome: float) -> None: #update based on expected 
        global K_factor
        delta_rate = K_factor*(outcome - expected_outcome)
        self.elo += delta_rate


def get_odds(elo_A:float,elo_B:float) -> float: #estimated probabiltiy of team A winning:
    global scale_factor
    E_a = 1/(1+(10**((elo_A.elo - elo_B.elo)/scale_factor)))
    return E_a

def predict(teamA, teamB) -> float: #take a list of Players in teamA and B and returns the predicted odds for team A
    teamA_avg_elo = sum([x.elo for x in teamA])/len(teamA)
    teamB_avg_elo = sum([x.elo for x in teamB])/len(teamB)
    E_a = get_odds(teamA_avg_elo,teamB_avg_elo)
    return E_a


def parse_id(id_chain: str) -> list: 
    ids = id_chain.split(';')
    return list(map(int, ids))

def name2id(name:str) -> int: # finds steam id based on name
    global df_players
    #matching_labels = df_players.index[df_players["name"] == name].tolist()
    first_label = next(iter(df_players.index[df_players["name"] == name]), None)

    return df_players.loc[first_label, "id"]

file_path1 = Path(__file__).resolve().parent / "matches_flat.csv"
file_path2 = Path(__file__).resolve().parent / "player_stats.csv"
df_matches = pd.read_csv(file_path1)
df_players = pd.read_csv(file_path2)

scale_factor = 400
K_factor = 35

players_dict = {} #key is playerID
#load players into a dict
for row in df_players.itertuples():
    players_dict[int(row.id)] = Player(row.id)

#print(df_matches):
itertime = 0
for row in df_matches.itertuples():
    itertime += 1
    if itertime > 10:
        break
    teamA_ids = parse_id(row.team_a_ids)
    teamB_ids = parse_id(row.team_b_ids)

    teamA_players = [players_dict[x] for x in teamA_ids]
    teamB_players = [players_dict[x] for x in teamB_ids]
    pred_odds_A = 
    



