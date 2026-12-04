import pandas as pd
from pathlib import Path


file_path = Path(__file__).resolve().parent / "player_stats.csv"
df = pd.read_csv(file_path)
#load observed wr for each player
print(df)
loopin = True
while loopin:
    player_name = input("type in player name: ")
    matches = df[df["name"].astype(str).str.strip() == player_name]
    if matches.empty:
        print(f"No player found for '{player_name}'.")
    else:
        print(matches)
        if matches.loc[int(f'{matches.head().index[0]}'),'games'] <= 10: #idk what vs code is on about with flagging this line
            print(f'Low sample size warning!')
        