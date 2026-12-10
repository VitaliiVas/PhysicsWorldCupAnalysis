# Physics of World Cup Shots

A small Python project that uses [StatsBomb open data](https://github.com/statsbomb/open-data) to look at every shot from the **2018 and 2022 FIFA World Cups** through a simple physics model: how far the shot was from goal, how fast the ball would need to travel to beat a goalkeeper's reaction time, and roughly how much force the kick would need. It then compares those numbers with how often shots from each distance actually turned into goals.

## How it works

`analysis.py`:

1. Downloads the match list for each tournament from the StatsBomb open-data repo.
2. Downloads the event data for every match and keeps only `Shot` events.
3. For each shot it computes:
   - **Distance to goal** – StatsBomb's 120 × 80 pitch coordinates are scaled to a 105 m × 68 m pitch, and the distance is measured to the centre of the goal (105, 34).
   - **Required speed** – the speed the ball needs to reach the goal before the keeper can react:
     `v = d / t_reaction`
   - **Required force** – the average force on the ball during foot contact, from the impulse–momentum relation:
     `F = m · v / t_contact`
   - **Outcome** (Goal, Saved, Blocked, Off T, Post, …) and a `success` flag (1 = goal).
   - **Distance bin**: `0-10m`, `10-15m`, `15-20m`, `20-25m`, `25-30m`, `>30m`.
4. Builds summary tables and writes everything to an Excel workbook.

### Physics assumptions

| Constant | Value | Meaning |
|---|---|---|
| `reaction_time` | 0.3 s | Goalkeeper reaction time |
| `contact_time` | 0.01 s | Time the foot is in contact with the ball |
| `ball_mass` | 0.43 kg | Mass of a regulation football |

These are deliberately simple: the model assumes a straight-line shot at constant speed and ignores air resistance, spin, shot angle, and the keeper's position. Change the constants at the top of `analysis.py` to see how they affect the results.

## Output

Running the script creates `statsbomb_2018_2022_world_cup_shot_analysis.xlsx` with five sheets:

| Sheet | Contents |
|---|---|
| `ShotData` | One row per shot: tournament, match, team, player, distance, required speed and force, outcome, success, distance bin |
| `SummaryByDistance` | Shot count, average/std distance, average speed, average/std force and success rate per distance bin |
| `SummaryByTournament` | Shots, goals, success rate, average distance and force for 2018 vs 2022 |
| `SummaryByOutcome` | Number of shots per outcome |
| `SummaryByTeam` | Shots, goals, success rate, average distance and force per team |

`statsbomb_100_match_shot_analysis.xlsx` is output from an earlier version of the script that covered only the 2018 World Cup (64 matches, 1,706 shots).

## Results

3,200 shots across 128 matches (1,706 in 2018 and 1,494 in 2022), of which 378 were goals.

| Distance | Shots | Avg. required speed | Avg. required force | Goal rate |
|---|---:|---:|---:|---:|
| 0–10 m | 765 | 24.7 m/s | ~3,500 N | 23.8% |
| 10–15 m | 797 | 40.8 m/s | ~5,800 N | 17.2% |
| 15–20 m | 615 | 58.4 m/s | ~8,400 N | 4.9% |
| 20–25 m | 600 | 74.6 m/s | ~10,700 N | 3.7% |
| 25–30 m | 314 | 90.1 m/s | ~12,900 N | 1.9% |
| > 30 m | 109 | 111.3 m/s | ~16,000 N | 0.9% |

| Tournament | Shots | Goals | Goal rate |
|---|---:|---:|---:|
| 2018 World Cup | 1,706 | 183 | 10.7% |
| 2022 World Cup | 1,494 | 195 | 13.1% |

**Takeaway:** goal rate falls sharply as distance grows. Beyond roughly 15–20 m, the speed needed to beat a 0.3 s reaction time is faster than almost any real shot (the hardest ever measured are around 55–60 m/s), which fits with long-range goals being rare and usually relying on the keeper being out of position or unsighted rather than on pure speed.

## Running it

Requires Python 3 and internet access (data is fetched from GitHub at run time).

```bash
pip install requests pandas openpyxl
python analysis.py
```

The script makes one request per match (about 130 in total), so it takes a minute or two.

## Data

Event data © [StatsBomb](https://statsbomb.com/), used under the terms of the [StatsBomb Open Data](https://github.com/statsbomb/open-data) licence. Competition ID 43 (FIFA World Cup), seasons 3 (2018) and 106 (2022).
