# AS Roma 2026/27: matches where Roma led and failed to win

**Updated to 19 December (22 matches). The visual feature is `feature.html`, built by `build_feature.py` from `matches.csv` and `goals_conceded.csv`.**

## Update: what changed after 3 November
- A fifth match joins the list: PSG 2-2 Roma (25 Nov). Roma led from 5' to 31'.
- Headline: Roma won 10 of 10 matches they led against non-Champions League sides, and 1 of 6 against Champions League clubs.
- The five dropped leads cost 12 points over 219 minutes of normal time spent in front.
- The 46-50' cluster has not recurred since 31 October. Goals conceded after 75' fell from 50% to 37% of the total.
- Since 29 November Roma have not led in a match: 1 goal scored, 6 conceded in four games.

The sections below are the 3 November version, kept for the match-level detail. Their totals are superseded by the figures above.

---

Data runs to 3 Nov 2026: 14 matches (10 in Serie A, 4 in the Champions League). The data is in `goals_conceded.csv` and the goal-timing counts come from `analyze.py`.
Minutes come from match reports and live blogs. Where sources gave different minutes (±1′), I kept the most common one. The Man United result is from live blogs on the same night.

## 1. The four matches in scope

| Date | Comp | Match | Roma's lead | Lost lead at | Result | Points dropped |
|---|---|---|---|---|---|---|
| 10 Sep | UCL MD1 | Fenerbahçe v Roma | 1-0 (Cristante 39′) | 48′ (Brown) | 1-1 D | 2 |
| 19 Sep | Serie A MD5 | Roma v Inter | **2-0** (Koné 6′, 37′) | 47′, 79′ (Lautaro ×2) | 2-2 D | 2 |
| 14 Oct | UCL MD2 | Roma v Real Madrid | 1-0, then **3-1** (De Roon 20′; Malen 51′, 57′) | 25′; 82′, 85′, 90′ | 3-4 L | 3 |
| 3 Nov | UCL MD4 | Man United v Roma | **2-0** (Soulé 11′, Malen pen 18′) | 58′ pen; 83′, 86′ (Cunha ×2) | 2-3 L | 3 |

Two matches were close calls. Roma won both, but they show the same weaknesses:
- **Cagliari 4-2:** Roma led 2-1 and conceded the equaliser at 81′. They won with goals at 85′ and 87′.
- **Udinese 5-2:** Roma led 4-0 at half-time, then conceded at 50′ and 78′.

Napoli 3-3 is out of scope because Roma never led. Como 0-0 is out because nobody scored.

## 2. The numbers

**Converting leads into wins**
- Roma led at some point in 12 of 14 matches and failed to win 4 of them (33%). That cost 10 points.
- **Serie A: 1 of 9 leads lost.** That is elite-level game management, and the cost was 2 points (Inter).
- **Champions League: 3 of 4 leads lost.** That cost 8 of the 12 available points. Roma have 4 points from 4 matches; holding those leads would have given them 12.
- Roma lost a **two-goal lead three times in seven weeks**: Inter 2-0, Real Madrid 3-1 and Man United 2-0.
- Every lead Roma held against a top-level opponent was lost: Inter, Real Madrid, Man United and Fenerbahçe. The one exception is Atalanta, where Roma's only lead came from the winner at 90+3′.

**When Roma concede (18 goals, all competitions)**

| Window | Goals | Share |
|---|---|---|
| 0-15′ | 1 | 6% |
| 16-30′ | 2 | 11% |
| 31-45′ | 0 | 0% |
| **46-60′** | **6** | **33%** |
| 61-75′ | 0 | 0% |
| **76-90+′** | **9** | **50%** |

- **83% of goals conceded came after half-time** (15 of 18).
- **5 goals came between 46′ and 50′**: Atalanta 47′, Fenerbahçe 48′, Inter 47′, Napoli 48′, Udinese 50′. That is more than a quarter of all goals conceded, inside a five-minute window. After Inter, Gasperini said it had happened for the third time ("è la terza volta") and called the goal "superficial, even presumptuous". The data backs him up, and it has happened twice more since.
- **61% of goals were conceded while Roma were winning** (11 of 18). Six came with the score level and one while Roma were behind. So Roma concede mainly when they are protecting a lead, not when they are chasing a game.

**Before and after 11 October**

| | Matches | Goals conceded | Per match | Conceded 76′ or later |
|---|---|---|---|---|
| Up to Inter (19 Sep) | 6 | 4 | 0.67 | 1 |
| From Como (11 Oct) | 8 | 14 | 1.75 | **8** |

## 3. Why it happens, ranked by how strong the evidence is

### A. Weakness right after half-time (strong evidence)
- Five matches with a goal conceded by the 50th minute is a repeating pattern, not chance.
- The coach admitted the problem publicly in September, so it has been identified, and it still happened again at Napoli and Udinese.
- In this pattern Roma fall asleep straight after the break. Lautaro scored 51 seconds after the restart following a poor defensive transition.
- It hurts most when Roma lead, because an early second-half goal gives the opponent 40 minutes of momentum. Gasperini said the 2-1 against Inter "changed the game".

### B. Fatigue and the late-game collapse, from 11 October (strong correlation, confounded)
- From 11 October Roma played **8 matches in 24 days**, every 3 to 4 days.
- 8 of the 9 goals conceded after 75′ came in that stretch.
- Both Champions League losses came 3 days after a league match.
- Gasperini's man-to-man, high-intensity 3-4-2-1 asks a lot physically. Italian coverage of the Inter match described Roma as "heavy-legged" in the second half.
- **Caveat:** fatigue does not explain the two September losses of a lead. Fenerbahçe and Inter both came after 5 days' rest. Fatigue makes the problem worse rather than causing it.

### C. Defending set pieces and crosses late in games (strong evidence in the Champions League)
- **Real Madrid:**
  - All three late goals followed Arda Güler deliveries. At least two came directly from corners.
  - From the 59th minute Roma conceded **6 corners and won none**.
  - Gasperini blamed passivity, "huge regret at those 3 corners", not individual errors. That points to the zonal and marking setup rather than personnel.
- **Man United:**
  - Balerdi miskicked a Bruno Fernandes cross for the 2-2.
  - The penalty was retaken because Cristante encroached.
- **Napoli:** McTominay's 48′ goal was a back-post header from a cross.

The pattern is that strong opponents switch to direct play and crosses when chasing a game, and Roma's back line does not cope.

### D. Changes in defence (moderate evidence; cause and effect unclear)
- First-choice centre-backs Mancini and Hermoso came off in all three matches where Roma lost a two-goal lead:
  - **Inter:** both came off in the second half.
  - **Real Madrid:** Mancini at 63′, Hermoso at 81′.
  - **Man United:** both at 75′.
- 6 of the 9 goals conceded in those matches came after the back line had been changed.
- Gasperini says the changes were forced by fatigue and players dropping out, and that losing defenders stopped him refreshing the attack. So this may be a symptom of squad depth rather than a tactical mistake. Either way, Roma's back three gets weaker exactly when the opponent pushes.

### E. Losing first-choice goalkeeper Svilar (moderate evidence)
- Svilar fractured a bone around 10 October. In both of his absences the problem became much bigger.
- Goals conceded by keeper:
  - **Svilar:** 4 in his matches.
  - **Gollini:** 11.
  - **Vásquez**, third choice: 3 in one match.
- Gollini spilled the Endrick header that led to Espí's goal against Real Madrid. Vásquez was beaten at his near post for United's winner.
- **Caveat:** this period overlaps exactly with the fixture pile-up and the stronger opponents, so the effect of the goalkeeper cannot be separated from them.

### F. Some leads flattered Roma (context)
- **Fenerbahçe:** Roma's xG was 0.48 against 1.57. Roma did not deserve the lead, and the draw was a fair result.
- **Inter:** Roma won the first half on xG (about 1.25 to 0.88) but lost the second half 0.43 to 1.49.
- **Real Madrid:** Roma lost on xG, about 1.43 to 1.83.
- **Man United:** this was a genuine collapse. Roma led 1.53 to 0.24 on xG at half-time.

So the issue is partly finishing early against good teams and then being outplayed after the break, not only bad luck late on.

## 4. Summary of the weak points
1. **The first five minutes of the second half:** 28% of goals conceded, five separate matches.
2. **The last 15 minutes against elite sides:** 50% of all goals conceded, and three two-goal leads gone.
3. **Defending aerial balls once opponents go direct:** corners and crosses decided the Real Madrid and Man United losses.
4. **Depth at centre-back and in goal:** forced changes and the third-choice keeper played in the key moments.
5. **Champions League versus Serie A:** a 1-in-9 rate of lost leads in the league against 3 in 4 in Europe points to quality of opponent, not general mentality.

## 5. Limits of this analysis
- The sample is small: 14 matches and 4 cases in scope. Treat the findings as strong signals, not proven facts.
- Minutes differ by ±1′ between sources. xG differs between providers by about 0.1 to 0.4, so I quote ranges.
- The Man United figures come from live blogs; full-time xG was not yet published.
- I could not get possession, PPDA or distance-covered data by game state. Those would show whether the drop-off is physical (distance and sprints) or tactical (Roma sitting deeper).
- The opponent sides in the Serie A matches without goals (Fiorentina, Lecce, Torino, Genoa, Como) could not be checked minute by minute. They do not affect the goals-conceded figures, but exact time spent in the lead is not measured.
