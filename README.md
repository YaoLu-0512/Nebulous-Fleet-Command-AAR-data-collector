# Nebulous-Fleet-Command-AAR-data-collector
A tool to collect data and gather further insights from after-action-reports of the game Nebulous: Fleet Command

To run the match outcome predictor with a crude elo implementation based on match history, follow these steps:
1. run players_to_csv.py to extract players
2. run matches_to_csv.py to extract data from matches
3. run csv_to_elo.py and follow the instrutions

A win rate look up is also implemented under naive_wr_retriever.py