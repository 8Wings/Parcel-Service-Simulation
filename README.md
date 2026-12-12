# Parcel Service Simulation

A parcel center needs to get parcels ready within 40 minutes. How do we choose a staffing plan, and what should the team do when the sorter fails? Start with a browser experiment, extend the queueing network in Python, then test and cost a recovery plan. This is a classroom model with synthetic inputs. It has no live connection to a facility.

## Getting started

Use Python 3.9 or later. The programs use only the standard library. No package installation is needed.

1. Open [the repository](https://github.com/8Wings/Parcel-Service-Simulation). Choose **Code → Download ZIP**, extract it and open the folder containing `app.py`, `advanced.py` and `recovery.py`. Alternatively, with Git installed, run the following two commands.

```sh
git clone https://github.com/8Wings/Parcel-Service-Simulation.git
cd Parcel-Service-Simulation
```

2. If you used the ZIP on Windows, open the extracted folder in Explorer, type `cmd` in its address bar and press Enter. In an existing Command Prompt use `cd /d "C:\Users\YourName\Downloads\Parcel-Service-Simulation-main"` with your actual folder. Type `dir` to check. On macOS or Linux use `cd ~/Downloads/Parcel-Service-Simulation-main` and `ls`. For the course ZIP the folder is called `parcel-queue-lab`. Substitute `python3` for `python` throughout on systems using that command.
3. Run one line at a time.

```sh
python --version
python -m unittest -v
python app.py
```

Select **Run comparison**. Stop with Ctrl+C or open a second terminal in the same folder for the advanced steps. If Python cannot find a file, check the current folder. If a CSV is locked, close Excel. Each run replaces its named output, so choose fresh CSV names for your own work. Keep the examples folder as a reference. If a command is missing from your copy, check the repository version.

## Stage 1 · Start with readiness


1. On GitHub choose **Code → Download ZIP**. Extract the ZIP and open a terminal in the folder containing **app.py**.
2. With Python 3.9 or newer, run `python app.py`. On systems where Python is named python3, use `python3 app.py`.
3. A browser tab opens. If needed, open the local address printed in the terminal. Select **Run comparison**. The first run uses 100 days. Set Days to 5 for a quick trial.
4. Change a setting and run again. **Daily CSV** exports paired results for Excel. **Save settings** downloads the current JSON inputs. Stop the local server with Ctrl+C.

Only the Python standard library and a modern browser are needed for the app. No installation of Python packages, account, network service or API key is required. The browser connects only to your local Python process. Open **Start Here.html** directly for the guided lesson and worked answers. The interface.html file is served by app.py.

### Three experiments

| Question | Sorting A / B per hour | Shelving workers A / B | Shelving rate per worker |
|---|---|---|---|
| Does sorting help? | 80 / 90 | 1 / 1 | 100 |
| What if shelving is slow? | 90 / 90 | 1 / 2 | 75 |
| Add shelving alone? | 80 / 80 | 1 / 2 | 75 |

Keep the other defaults. For the first experiment expect about 24.22 versus 17.43 minutes from acceptance to readiness. For the second expect 30.01 versus 15.68. In the third, 33.13 versus 23.06. Positive savings favor B. Report the mean, percentage exceeding the threshold, and backlog at closing. Explain why a lower mean alone cannot establish a deadline guarantee.

### Change inputs and study the code

- Edit **parameters.json** or change any of the 13 inputs in the form. Rates are hourly, thresholds are minutes and the relabel fraction is a probability between 0 and 1. Morning demand lasts two hours and later demand lasts eight. Reuse a seed to reproduce a run.
- Run `python app.py --config my_settings.json` to load saved settings. Run `python app.py --batch --config parameters.json > comparison.json` to save results without a browser. Use a fresh output filename for each experiment.
- **parcel_network.py** contains the event calendar, FIFO queues, routing, server allocation and checks. Run it directly to reproduce the three fixed teaching designs. This overwrites daily_results.csv and visits.csv in your current folder. **app.py** calls the same engine with two adjustable designs.
- **Parcel Network.ipynb** contains the complete model and exercises for an existing Jupyter environment. Run from top to bottom in a fresh working directory. It writes three CSVs. **worked_output.txt** records a reference run.
- Run `python -m unittest -v` in the project folder to check event order, waits, matching, repeatability and input handling.

### Scope and interpretation

An accepted parcel visits identification, optional replacement labeling, sorting and shelving. Both paths merge at sorting. Ready means shelving is complete with immediate notification. Recipient arrivals and collection are separate processes outside this boundary. The five-person warm-up illustrates a separate single counter.

The course Case Background §§2.1–2.3 gives a 600-parcel expected day with arrivals of 120/hour and then 45/hour, plus one-sixth relabeling. Conceptual System Design §11 supplies identification at 120/hour and A0/A90 sorting rates of 80/90 per hour. Queueing Study Q10 v1.1 §Q10.2 supplies the warm-up. All necessary values appear here.

The stochastic arrivals, exponential service, independent routing, dedicated relabeling at 30/hour, shelving capacity, staffing alternatives and readiness threshold are teaching assumptions. This offline simulation uses no measured live feed. Each day starts empty with unlimited queues. At hour ten arrivals stop and all remaining jobs finish. Very low capacities can yield large overtime. Daily means receive equal weight. The results compare matched days using identical parcel workloads. The approximate 95% interval uses the standard error of independent daily paired differences and is shown for at least 30 days. It describes simulation error under these assumptions.

The sample CSVs use the 40-minute diagnostic. Station waiting is reported per accepted parcel, including zero for a skipped station. Peak counts exclude parcels in service. In visits.csv timestamps are minutes from 08:00. The label A90+S in the fixed examples means two shelving workers with sorting at 90/hour.

## Stage 2 · Follow the parcel until collection

The browser stops at readiness. The extended model uses its own inputs, independent of the browser and parameters.json. Run these commands in the project folder.

```sh
python advanced.py --help
python advanced.py --days 5 --output trial.csv --trace trace.csv
python advanced.py
python advanced.py --output normal.csv
python advanced.py --slots 80 --output tight.csv
python advanced.py --slots 320 --output room.csv
python advanced.py --outage 30 --output outage.csv
python advanced.py --outage 10 --output restore10.csv
```

The default run writes advanced_daily.csv. Each file has one row per day per policy. Filter by policy in Excel and average ready_min, late_pct, peak_slots, shelf_wait_min, collected_min and cost. Each day gets equal weight. late_count counts parcels taking strictly more than 40 minutes to become ready. uncollected_at_close counts parcels still in the system at minute 600. Trace output covers the first flexible day only. Filter by parcel and subtract entered from start to check each wait. A sorting interval may include downtime.

**Inputs.** Use --days 100 and --seed 4555 to reproduce the examples. Each seed generates one independent day, shared across policies. Use --slots 160 and --pickup 120 for the reference storage capacity and mean delay in minutes. --outage sets minutes without sorting starting at minute 60. --threshold 40 sets the parcel deadline and --limit 20 sets the maximum mean daily late percentage. --staff-cost 250 and --penalty 5 set the daily helper charge and cost per late parcel. Example sensitivity run:

```sh
python advanced.py --pickup 90 --slots 160 --days 100 --seed 4555 --threshold 40 --limit 20 --staff-cost 250 --penalty 5 --output faster_pickup.csv
```

**Network.** Arrivals follow a Poisson process with two demand periods. Identify → optional relabel → sort → shelve → wait for recipient → collect. One regular worker at each station has an exponential service time with rate 120, 30, 80, 75 or 100 per hour, respectively. This deliberately uses the slow shelving case. Pickup delay is exponential and starts at readiness. Each job reserves one slot at shelving start and releases it at collection completion. Other waiting lines have unlimited room and use first come, first served. At closing, arrivals stop and the model drains. Real operations may carry inventory overnight.

**Predict congestion first.** During the peak, expected relabel demand is 120/6 = 20 per hour. Sorting faces up to 120 per hour against 80 per hour of regular capacity. A steady-state M/M/1 formula at that peak would assume a stable line, which the sustained load cannot support. The peak ends, arrivals slow and the queues interact. Simulate the changing backlog. Compare time to readiness with time to collection.

**Code walkthrough.** Open advanced.py at simulate_day. Each heap entry stores time, a tie breaker, event type, parcel, route position and worker. Follow one parcel in trace.csv.

1. workload generates arrivals, routes and service requirements before staffing choices. The same parcel draws are reused under every alternative.
2. The calendar loop advances to the smallest time and processes all events at that instant. A completion releases a worker. At collection completion, `reserved -= 1` also releases storage.
3. dispatch assigns regular workers first. baseline has no helper. sort and shelf dedicate the extra worker. flex chooses the longer eligible line with ties going to sorting. Switching is instantaneous between jobs. A full shelf blocks shelving starts. A stopped sorter blocks all sorting starts.
4. start removes the first waiting job, calculates its finish and schedules a new event. Work interrupted by failure resumes with its remaining duration. A repair event wakes the dispatcher even when nothing else finishes.
5. To experiment with a new tie rule, make a copy of advanced.py, reverse the order of Sort and Shelve in the flex choices list and run your copy with the same seeds. Compare daily differences with the original before drawing a conclusion.

### Five activities and worked checks

1. **Trace a slot (4 min).** A is ready at minute 4. B joins at 5. A's recipient starts collection at 10 and finishes two minutes later. When can B start its one minute of shelving? The slot releases at 12. B waits seven minutes and is ready at 13. See test_slot_released_on_completion.
2. **Test space (6 min).** Compare the two storage runs. With 80 versus 320 slots, baseline readiness averages 158.48 versus 33.13 minutes, late rates are 83.90% versus 38.42%, and mean daily peak occupancy is 80 versus 147.56. Even flex at 80 slots misses the target. Test restoring 160 slots with flex.
3. **Interrupt sorting (5 min).** At 160 slots compare flex with normal equipment and a 30-minute stop. Mean readiness rises from 8.01 to 17.63 minutes. The mean daily late percentage rises from 0.24% to 22.48%. A low overall mean can hide a missed deadline for many parcels.
4. **Choose staffing (7 min).** Screen for at most 20% late, then minimize modeled daily cost among passing policies. Normal results follow. Costs exclude common fixed expenses. This compares four designs and does not prove global optimality.

|Policy|Late|Daily cost (USD)|
|---|---:|---:|
|baseline|38.46%|1,167.35|
|sort|31.09%|1,193.70|
|shelf|24.70%|1,002.35|
|flex|0.24%|257.75|

5. **Recover service (5 min).** Keep flex and 160 slots. A spare restores full sorting capacity after ten minutes while the primary repair continues. Compare outage.csv and restore10.csv, then check the economics below.

## Stage 3 · Recommend a recovery plan

```sh
python recovery.py --help
python recovery.py
python recovery.py --repair 30 --switch 20 --output drill.csv
python recovery.py --switch 10 --charge 200 --incidents 6 --annual 3000 --output rare.csv
```

recovery.py runs the same flex day twice, using the earlier of repair and switchover for the second run. Each simulated day has one incident. The team initiates activation at failure and pays the charge even if repair wins. The model assumes a working independent spare, full throughput when restored and no lost work. The default file is recovery.csv. The example half-width uses 1.96 times the standard error of the paired daily savings for 30 or more days.

|Flex, same 100 days|Mean readiness|Mean daily late|Service test|
|---|---:|---:|---|
|30 minutes stopped|17.63 min|22.48%|Fail|
|20 minutes stopped|13.93 min|10.75%|Pass|
|10 minutes stopped|10.40 min|1.68%|Pass|

The ten-minute response saves $933.65 − $302.80 = **$630.85 per incident** before backup costs. A $200 activation charge leaves $430.85. At 12 incidents per year and $3,000 annual fixed cost, annual net savings are 12 × $430.85 − $3,000 = **$2,170.20**. Seven incidents cover the fixed cost. Six yield a $414.90 loss. The costs and frequency are classroom assumptions. Estimate them locally. Treat service compliance and financial return as separate tests.

**Submit a recommendation.** Specify the staffing rule, spare readiness, who initiates the switch and how to verify sustained throughput. Run timed drills on different shifts. Estimate times on one sample and validate on separate days using anonymous timestamps, queues and lateness. Re-run with observed downtime. Investigate common power or software failures and reduced backup capacity before relying on the spare. A mean across simulated days does not guarantee compliance on every day. State one result that would change your decision.
