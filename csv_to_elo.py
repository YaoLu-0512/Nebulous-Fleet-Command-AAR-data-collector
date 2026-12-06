import pandas as pd
import numpy as np
from pathlib import Path


class Player:
    def __init__(self,playerid:int):
        self.elo = 1500
        self.id = playerid
        self.games_recorded = 0

    def update_elo(self,outcome: int,expected_outcome: float) -> None: #update based on expected 
        global K_factor
        delta_rate = K_factor*(outcome - expected_outcome)
        self.elo += delta_rate


def get_odds(elo_A:float,elo_B:float) -> float: #estimated probabiltiy of team A winning:
    global scale_factor
    E_a = 1/(1+(10**((elo_B - elo_A)/scale_factor)))
    return E_a

def predict(teamA, teamB) -> float: #take a list of Players in teamA and B and returns the predicted odds for team A
    teamA_avg_elo = sum([x.elo for x in teamA])/len(teamA)
    #print(f'average elo for team A is {teamA_avg_elo}')
    teamB_avg_elo = sum([x.elo for x in teamB])/len(teamB)
    #print(f'average elo for team B is {teamB_avg_elo}')
    E_a = get_odds(teamA_avg_elo,teamB_avg_elo)
    return E_a

def parse_id(id_chain) -> list[int]:
    if pd.isna(id_chain):
        return []
    cleaned = str(id_chain).strip().rstrip(';')
    if not cleaned:
        return []
    return [int(x.strip().removesuffix('.0')) for x in cleaned.split(';') if x.strip()]

def name2id(name: str) -> int:
    global df_players
    # Case-insensitive & whitespace-safe lookup
    mask = df_players["name"].astype(str).str.strip().str.lower() == name.strip().lower()
    first_label = next(iter(df_players.index[mask]), None)
    if first_label is None:
        raise KeyError(name)
    return int(str(df_players.loc[first_label, "id"]).strip().removesuffix('.0'))

def main_predict():
    global players_dict
    teamA_names = []
    teamB_names = []

    while True:
        inin = input('insert ANS team member, type FINISH to end: ').strip()
        if inin.upper() == 'FINISH':
            if not teamA_names:
                print("ANS team cannot be empty. Enter at least one player.")
                continue
            break
        if inin:
            teamA_names.append(inin)

    while True:
        inin2 = input('insert OSP team member, type FINISH to end: ').strip()
        if inin2.upper() == 'FINISH':
            if not teamB_names:
                print("OSP team cannot be empty. Enter at least one player.")
                continue
            break
        if inin2:
            teamB_names.append(inin2)

    teamA = []
    teamB = []
    not_found = []

    for name in teamA_names:
        try:
            pid = name2id(name)
            teamA.append(players_dict[pid])
        except KeyError:
            not_found.append(name)
            teamA.append(Player(0))

    for name in teamB_names:
        try:
            pid = name2id(name)
            teamB.append(players_dict[pid])
        except KeyError:
            not_found.append(name)
            teamB.append(Player(0))

    if not_found:
        print(f"Could not find the following players (defaulted to 1500 Elo): {', '.join(not_found)}")
    #print(teamA,teamB)
    odds4team_A = predict(teamA, teamB)
    print(f'odds for team A (ANS) is {odds4team_A:.1%}')
    print(f'odds for team B (OSP) is {1 - odds4team_A:.1%}')

file_path1 = Path(__file__).resolve().parent / "matches_flat.csv"
file_path2 = Path(__file__).resolve().parent / "player_stats.csv"
# Force string dtype on ID columns so 17-digit Steam IDs never lose precision as floats
df_matches = pd.read_csv(file_path1, dtype={"team_a_ids": str, "team_b_ids": str})
df_players = pd.read_csv(file_path2, dtype={"id": str})
df_matches = df_matches.sort_values("time")

players_dict = {} #key is playerID
for row in df_players.dropna(subset=["id"]).itertuples():
    pid = int(str(row.id).strip().removesuffix('.0'))
    players_dict[pid] = Player(pid)

scale_factor = 400
K_factor = 35
#print(df_matches):

for row in df_matches.itertuples():

    teamA_ids = parse_id(row.team_a_ids)
    teamB_ids = parse_id(row.team_b_ids)
    if not teamA_ids or not teamB_ids:
        continue

    # Create a default Player(1500 Elo) if the Steam ID wasn't in player_stats.csv
    for pid in teamA_ids + teamB_ids:
        if pid not in players_dict:
            players_dict[pid] = Player(pid)

    teamA_players = [players_dict[x] for x in teamA_ids]
    teamB_players = [players_dict[x] for x in teamB_ids]
    pred_odds_A = predict(teamA_players,teamB_players)
    pred_odds_B = 1 - pred_odds_A

    for player in teamA_players:
        player.update_elo(row.team_a_win,pred_odds_A)
        player.games_recorded +=1
    for player in teamB_players:
        player.update_elo((1-row.team_a_win),pred_odds_B)
        player.games_recorded +=1
    
main_predict()