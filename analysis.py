import math
import requests
import pandas as pd

# =========================
# Physics assumptions
# =========================
reaction_time = 0.3      # seconds
contact_time = 0.01      # seconds
ball_mass = 0.43         # kg

force_factor = ball_mass / (reaction_time * contact_time)

# =========================
# Choose tournaments
# =========================
world_cups = [
    (43, 3, "2018 World Cup"),
    (43, 106, "2022 World Cup")
]

# =========================
# Helper functions
# =========================
def distance_to_goal(location):
    x, y = location

    # StatsBomb pitch: 120 x 80
    # Real pitch estimate: 105 m x 68 m
    x_m = x * 105 / 120
    y_m = y * 68 / 80

    goal_x_m = 105
    goal_y_m = 34

    return math.hypot(goal_x_m - x_m, goal_y_m - y_m)


def bin_distance(d):
    if d < 10:
        return "0-10m"
    elif d < 15:
        return "10-15m"
    elif d < 20:
        return "15-20m"
    elif d < 25:
        return "20-25m"
    elif d < 30:
        return "25-30m"
    else:
        return ">30m"


# =========================
# Collect shot data
# =========================
all_shots = []

for competition_id, season_id, tournament_name in world_cups:
    print(f"\nLoading matches for {tournament_name}...")

    matches_url = (
        f"https://raw.githubusercontent.com/statsbomb/open-data/master/"
        f"data/matches/{competition_id}/{season_id}.json"
    )

    matches_response = requests.get(matches_url)
    matches_response.raise_for_status()
    matches = matches_response.json()

    match_ids = [match["match_id"] for match in matches]

    print(f"Found {len(match_ids)} matches.")

    for match_id in match_ids:
        print(f"Processing {tournament_name}, match {match_id}...")

        events_url = (
            f"https://raw.githubusercontent.com/statsbomb/open-data/master/"
            f"data/events/{match_id}.json"
        )

        events_response = requests.get(events_url)
        events_response.raise_for_status()
        events = events_response.json()

        for event in events:
            if event["type"]["name"] != "Shot":
                continue

            distance = distance_to_goal(event["location"])
            required_speed = distance / reaction_time
            required_force = required_speed * force_factor
            outcome = event["shot"]["outcome"]["name"]

            all_shots.append({
                "tournament": tournament_name,
                "match_id": match_id,
                "team": event["team"]["name"],
                "player": event["player"]["name"],
                "distance_m": distance,
                "required_speed_mps": required_speed,
                "required_force_N": required_force,
                "outcome": outcome,
                "success": 1 if outcome == "Goal" else 0,
                "distance_bin": bin_distance(distance)
            })


# =========================
# Create DataFrame
# =========================
df = pd.DataFrame(all_shots)

print("\nTotal shots collected:", len(df))

# =========================
# Summary by distance
# =========================
summary_by_distance = (
    df.groupby("distance_bin")
    .agg(
        shots=("distance_m", "count"),
        avg_distance=("distance_m", "mean"),
        std_distance=("distance_m", "std"),
        avg_required_speed=("required_speed_mps", "mean"),
        avg_force=("required_force_N", "mean"),
        std_force=("required_force_N", "std"),
        success_rate=("success", "mean")
    )
    .reset_index()
)

# =========================
# Summary by tournament
# =========================
summary_by_tournament = (
    df.groupby("tournament")
    .agg(
        shots=("success", "count"),
        goals=("success", "sum"),
        success_rate=("success", "mean"),
        avg_distance=("distance_m", "mean"),
        avg_force=("required_force_N", "mean")
    )
    .reset_index()
)

# =========================
# Summary by outcome
# =========================
summary_by_outcome = (
    df.groupby("outcome")
    .size()
    .reset_index(name="shots")
)

# =========================
# Summary by team
# =========================
summary_by_team = (
    df.groupby("team")
    .agg(
        shots=("success", "count"),
        goals=("success", "sum"),
        success_rate=("success", "mean"),
        avg_distance=("distance_m", "mean"),
        avg_force=("required_force_N", "mean")
    )
    .reset_index()
    .sort_values("shots", ascending=False)
)

# =========================
# Save to Excel
# =========================
output_file = "statsbomb_2018_2022_world_cup_shot_analysis.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
    df.to_excel(writer, index=False, sheet_name="ShotData")
    summary_by_distance.to_excel(writer, index=False, sheet_name="SummaryByDistance")
    summary_by_tournament.to_excel(writer, index=False, sheet_name="SummaryByTournament")
    summary_by_outcome.to_excel(writer, index=False, sheet_name="SummaryByOutcome")
    summary_by_team.to_excel(writer, index=False, sheet_name="SummaryByTeam")

print(f"\nDone. File saved as: {output_file}")