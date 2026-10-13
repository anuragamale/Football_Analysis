import numpy as np
import pandas as pd

np.random.seed(42)

# ── Name components ────────────────────────────────────────────────────────────
first_names = [
    "James", "Liam", "Oliver", "Noah", "William", "Elijah", "Benjamin", "Lucas",
    "Mason", "Ethan", "Aiden", "Logan", "Jackson", "Sebastian", "Jack", "Owen",
    "Theodore", "Caleb", "Henry", "Samuel", "Gabriel", "Mateo", "Leo", "Wyatt",
    "Ryan", "Nathan", "Dylan", "Isaac", "Josiah", "Christian", "Daniel", "Matthew",
    "Jayden", "Elias", "Aaron", "Adam", "Hunter", "Thomas", "Connor", "Evan",
    "Jordan", "Dominic", "Austin", "Parker", "Chase", "Brayden", "Colton", "Nolan",
    "Landon", "Cameron", "Asher", "Angel", "Isaiah", "Andrew", "Eli", "Roman",
    "Adrian", "Jaxon", "Jonathan", "Xavier", "Brody", "Jace", "Kyle", "Levi",
    "Jeremiah", "Jake", "Ian", "Miles", "Everett", "Maxwell", "Vincent", "Julian",
    "Easton", "Silas", "Marcus", "Ryder", "Antonio", "Brooks", "Emmett", "Cooper",
    "Finn", "Cole", "Sawyer", "Declan", "Axel", "Leon", "Rowan", "Micah",
    "Carson", "Grant", "Rafael", "Rhys", "Tobias", "Kai", "Damian", "Hugo",
    "Erik", "Flynn", "Reid", "Caden",
]
last_names = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Wilson", "Taylor", "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin",
    "Thompson", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen",
    "Hill", "Flores", "Green", "Adams", "Nelson", "Baker", "Rivera", "Campbell",
    "Mitchell", "Carter", "Roberts", "Evans", "Turner", "Phillips", "Parker", "Edwards",
    "Collins", "Stewart", "Morris", "Murphy", "Rogers", "Cook", "Morgan", "Bell",
    "Bailey", "Cooper", "Reed", "Richardson", "Cox", "Howard", "Ward", "Torres",
    "Peterson", "Gray", "Ramirez", "James", "Watson", "Brooks", "Kelly", "Sanders",
    "Price", "Bennett", "Wood", "Barnes", "Ross", "Henderson", "Coleman", "Jenkins",
    "Perry", "Powell", "Long", "Patterson", "Hughes", "Flores", "Washington", "Butler",
    "Simmons", "Foster", "Bryant", "Gonzalez", "Alexander", "Russell", "Griffin", "Diaz",
    "Hayes", "Myers", "Ford", "Hamilton", "Graham", "Sullivan", "Wallace", "Woods",
    "Cole", "West", "Jordan", "Owens",
]

teams = [
    "Arsenal FC", "Chelsea FC", "Liverpool FC", "Manchester City",
    "Manchester United", "Tottenham Hotspur", "Newcastle United", "Aston Villa",
]

# ── Position distribution: ~8 GK, ~30 DEF, ~35 MID, ~27 FWD ──────────────────
positions = (["GK"] * 8) + (["DEF"] * 30) + (["MID"] * 35) + (["FWD"] * 27)
np.random.shuffle(positions)  # shuffle before assignment

n_players = 100
seasons = ["2022-23", "2023-24", "2024-25"]

# ── Fixed per-player attributes ────────────────────────────────────────────────
player_ids    = np.arange(1, n_players + 1)
player_names  = [f"{first_names[i]} {last_names[i]}" for i in range(n_players)]
player_teams  = [teams[i % len(teams)] for i in range(n_players)]
player_pos    = positions  # already shuffled, length 100
player_ages   = np.random.randint(18, 37, size=n_players)  # 18–36 inclusive

# ── Position-specific stat ranges ─────────────────────────────────────────────
stat_ranges = {
    #          goals    assists  pass_acc    dribbles
    "GK":  dict(goals=(0, 1),   assists=(0, 1),   pass_acc=(70, 90), dribbles=(0, 3)),
    "DEF": dict(goals=(0, 5),   assists=(0, 6),   pass_acc=(72, 88), dribbles=(5, 30)),
    "MID": dict(goals=(1, 12),  assists=(2, 14),  pass_acc=(75, 92), dribbles=(10, 60)),
    "FWD": dict(goals=(5, 30),  assists=(1, 15),  pass_acc=(65, 85), dribbles=(15, 80)),
}

rows = []
for season in seasons:
    for i in range(n_players):
        pos  = player_pos[i]
        sr   = stat_ranges[pos]

        matches_played  = int(np.random.randint(1, 39))          # 1–38
        minutes_played  = int(matches_played * np.random.randint(75, 96))
        goals           = int(np.random.randint(sr["goals"][0],   sr["goals"][1]   + 1))
        assists         = int(np.random.randint(sr["assists"][0], sr["assists"][1] + 1))
        shots           = int(goals * np.random.randint(4, 9) + np.random.randint(0, 4))
        shots_on_target = int(shots * np.random.uniform(0.40, 0.60))
        pass_accuracy   = round(float(np.random.uniform(sr["pass_acc"][0], sr["pass_acc"][1])), 1)
        dribbles        = int(np.random.randint(sr["dribbles"][0], sr["dribbles"][1] + 1))
        yellow_cards    = int(np.random.randint(0, 11))           # 0–10
        red_cards       = int(np.random.randint(0, 4))            # 0–3

        rows.append({
            "player_id":        player_ids[i],
            "player_name":      player_names[i],
            "team":             player_teams[i],
            "position":         pos,
            "season":           season,
            "age":              int(player_ages[i]),
            "matches_played":   matches_played,
            "minutes_played":   minutes_played,
            "goals":            goals,
            "assists":          assists,
            "shots":            shots,
            "shots_on_target":  shots_on_target,
            "pass_accuracy":    pass_accuracy,
            "dribbles":         dribbles,
            "yellow_cards":     yellow_cards,
            "red_cards":        red_cards,
        })

df = pd.DataFrame(rows)

# ── Rating: weighted composite of normalised components ───────────────────────
def minmax(s):
    mn, mx = s.min(), s.max()
    return (s - mn) / (mx - mn) if mx > mn else pd.Series(0.5, index=s.index)

goals_norm   = minmax(df["goals"])
assists_norm = minmax(df["assists"])
pass_norm    = minmax(df["pass_accuracy"])
min_norm     = minmax(df["minutes_played"])
sot_norm     = minmax(df["shots_on_target"])

composite = (
    goals_norm   * 0.25 +
    assists_norm * 0.20 +
    pass_norm    * 0.20 +
    min_norm     * 0.20 +
    sot_norm     * 0.15
)
df["rating"] = (composite * (9.5 - 5.0) + 5.0).round(2)

# ── Write CSV with comment header ─────────────────────────────────────────────
out_path = "football_players.csv"
with open(out_path, "w", encoding="utf-8") as f:
    f.write("# SYNTHETIC DATA — not real football statistics\n")
    df.to_csv(f, index=False)

print(f"Written: {out_path}")
print(f"Shape  : {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"Nulls  : {df.isnull().sum().sum()}")
print(df.dtypes)
