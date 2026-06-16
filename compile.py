import pandas as pd 

files = ['data/20-21.csv', 'data/21-22.csv', 'data/22-23.csv', 'data/23-24.csv', 'data/24-25.csv', 'data/25-26.csv']

columns = ['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG','FTR', 'AvgH', 'AvgD', 'AvgA']

home_form = []
away_form = []

# Combine All The CSV Files
df = pd.concat(
    [pd.read_csv(f, usecols=columns) for f in files],
    ignore_index=True
)

# Sort According To Date
df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)
df = df.sort_values("Date").reset_index(drop=True)

# Converting Full Time Results To Numbers From H,A,D
df["Result"] = df["FTR"].replace({
    "H" : 1,
    "A" : 2,
    "D" : 0
})

# Adding Six Additional Columns For Form Tracking
new_cols = ['home_form', 'away_form', 'home_goal_last5', 'away_goal_last5',
            'home_conceded_last5', 'away_conceded_last5', 'home_win_rate', 
            'away_win_rate','Home_GD_last5','Away_GD_last5',
            'home_h2h_wins', 'away_h2h_wins', 'h2h_draws'
            ]
for col in new_cols:
    df[col] = 0.0

# Constructing Feature Values --------------------------------------------------------------------------------------------------------------
# Get All Previous Matches For A Team Before A Given Date
def getPreviousMatches(df, teamName, current_date):
    previous = df[
        (
            (df["HomeTeam"] == teamName) | 
            (df["AwayTeam"] == teamName)
        ) &
            (df["Date"] < current_date)
    ]

    return previous.sort_values("Date")

# Calculate Form For A Team Based On Last 5 Matches, 3 Points For Win, 1 Point For Draw, 0 For Loss
def calculateForm(previous_matches, team, n=5):
    
    last_n = previous_matches.tail(n)
    points = 0 

    for _, x in last_n.iterrows():
        if x["HomeTeam"] == team:
            if x["Result"] == 1:
                points = points + 3
            elif x["Result"] == 0:
                points = points + 1
        elif x["AwayTeam"] == team:
            if x["Result"] == 2:
                points = points + 3
            elif x["Result"] == 0:
                points = points + 1

    return points 

# Calculate Total Goals Scored By A Team In Last 5 Matches
def calculateGoals(previous_matches, team, n = 5 ):
    last_n = previous_matches.tail(n)
    goals = 0

    for _, x in last_n.iterrows():
        if x["HomeTeam"] == team:
            goals = goals + x["FTHG"]
        if x["AwayTeam"] == team:
            goals = goals + x["FTAG"]

    return goals

# Calculate Total Concded Goals By A Team In Last 5 Matches
def calculateConceded(previous_matches, team, n=5):
    last_n = previous_matches.tail(n)
    conceded = 0

    for _, x in last_n.iterrows():
        if x["HomeTeam"] == team:
            conceded = conceded + x["FTAG"]
        if x["AwayTeam"] == team:
            conceded = conceded + x["FTHG"]
    return conceded

# Calculate Win Rate For A Team Based On All Previous Matches
def calculateWinRate(previous_matches, team):

    matches = len(previous_matches)

    if matches == 0:
        return 0
    
    wins = 0

    for _, x in previous_matches.iterrows():
        if x["HomeTeam"] == team and x["Result"] == 1:
            wins = wins + 1
        elif x["AwayTeam"] == team and x["Result"] == 2:
            wins = wins + 1

    return wins/matches

# Calculate Goal Differece For A Team Based on Last 5 Matches
def calculateGoalDifference(previous_matches, team, n=5):
    last_n = previous_matches.tail(n)
    gd = 0

    for _, x in last_n.iterrows():
        if x["HomeTeam"] == team:
            gd = (gd + x["FTHG"]) - x["FTAG"]
        elif x["AwayTeam"] == team:
            gd = gd + x["FTAG"] - x["FTHG"]

    return gd

# Get Previous H2H Matches
def getHeadToHead(df, home_team, away_team, current_date):
    h2h = df[
        (
            (
                (df["HomeTeam"] == home_team) & (df["AwayTeam"] == away_team)
            ) |
            (
                (df["HomeTeam"] == away_team) & (df["AwayTeam"] == home_team)
            )
        )
        &
        (df["Date"] < current_date)
    ]

    return h2h.sort_values("Date")

# Calculate h2h For Last 5 Games
def calculateH2H(h2h_matches, home_team, away_team):
    last_n = h2h_matches
    home = 0
    away = 0
    draw = 0

    for _, x in last_n.iterrows():
        if x["Result"] == 0:
            draw = draw + 1
        elif x["Result"]  == 1:
            if x["HomeTeam"] == home_team:
                home  = home + 1
            else:
                away = away + 1
        elif x["Result"] == 2:
            if x["AwayTeam"] == home_team:
                home = home + 1
            else:
                away = away + 1
    
    return home, away, draw


#------------------------------------------------------------------------------------------------------------------------------------

# Iterate Through Each Match, Get Previous Matches For Both Teams, Calculate Form, Goals Scored And Win Rate, And Update The DataFrame
for i, row in df.iterrows():
    home_team = row["HomeTeam"]
    away_team = row["AwayTeam"]
    match_date = row["Date"]

    home_prev = getPreviousMatches(df, home_team, match_date)
    away_prev = getPreviousMatches(df, away_team, match_date)
    h2h_matches = getHeadToHead(df, home_team, away_team, match_date)
    home_h2h, away_h2h, draws = calculateH2H(h2h_matches, home_team, away_team)

    df.at[i, "home_form"] = calculateForm(home_prev, home_team)
    df.at[i, "away_form"] = calculateForm(away_prev, away_team)
    df.at[i, "home_goal_last5"] = calculateGoals(home_prev, home_team)
    df.at[i, "away_goal_last5"] = calculateGoals(away_prev, away_team)
    df.at[i, "home_conceded_last5"] = calculateConceded (home_prev, home_team)
    df.at[i, "away_conceded_last5"] = calculateConceded (away_prev, away_team)
    df.at[i, "home_win_rate"] = calculateWinRate(home_prev, home_team)
    df.at[i, "away_win_rate"] = calculateWinRate(away_prev, away_team)
    df.at[i, "Home_GD_last5"] = calculateGoalDifference(home_prev, home_team)
    df.at[i, "Away_GD_last5"] = calculateGoalDifference(away_prev, away_team)
    df.at[i, "home_h2h_wins"] = home_h2h
    df.at[i, "away_h2h_wins"] = away_h2h
    df.at[i, "h2h_draws"] = draws
    

# Save And Create A new CSV File With All The Combined Data And New Features
df.to_csv("combined.csv", index=False)





