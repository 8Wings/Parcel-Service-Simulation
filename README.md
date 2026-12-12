# Parcel-service queueing lab

Which change gets parcels ready sooner, faster sorting or more shelving capacity? Simulate the same arrivals under two designs and see where waiting moves.

## Run locally

1. On GitHub choose **Code → Download ZIP**. Extract the ZIP and open a terminal in the folder containing **app.py**.
2. With Python 3.9 or newer, run `python app.py`. On systems where Python is named python3, use `python3 app.py`.
3. A browser tab opens. If needed, open the local address printed in the terminal. Select **Run comparison**. The first run uses 100 days. Set Days to 5 for a quick trial.
4. Change a setting and run again. **Daily CSV** exports paired results for Excel. **Save settings** downloads the current JSON inputs. Stop the local server with Ctrl+C.

Only the Python standard library and a modern browser are needed for the app. No installation of Python packages, account, network service or API key is required. The browser connects only to your local Python process. Open **Start Here.html** directly for the guided lesson and worked answers. The interface.html file is served by app.py.

## Three experiments

| Question | Sorting A / B per hour | Shelving workers A / B | Shelving rate per worker |
|---|---|---|---|
| Does sorting help? | 80 / 90 | 1 / 1 | 100 |
| What if shelving is slow? | 90 / 90 | 1 / 2 | 75 |
| Add shelving alone? | 80 / 80 | 1 / 2 | 75 |

Keep the other defaults. For the first experiment expect about 24.22 versus 17.43 minutes from acceptance to readiness. For the second expect 30.01 versus 15.68. In the third, 33.13 versus 23.06. Positive savings favor B. Report the mean, percentage exceeding the threshold, and backlog at closing. Explain why a lower mean alone cannot establish a deadline guarantee.

## Change inputs and study the code

- Edit **parameters.json** or change any of the 13 inputs in the form. Rates are hourly, thresholds are minutes and the relabel fraction is a probability between 0 and 1. Morning demand lasts two hours and later demand lasts eight. Reuse a seed to reproduce a run.
- Run `python app.py --config my_settings.json` to load saved settings. Run `python app.py --batch --config parameters.json > comparison.json` to save results without a browser. Use a fresh output filename for each experiment.
- **parcel_network.py** contains the event calendar, FIFO queues, routing, server allocation and checks. Run it directly to reproduce the three fixed teaching designs. This overwrites daily_results.csv and visits.csv in your current folder. **app.py** calls the same engine with two adjustable designs.
- **Parcel Network.ipynb** contains the complete model and exercises for an existing Jupyter environment. Run from top to bottom in a fresh working directory. It writes three CSVs. **worked_output.txt** records a reference run.
- Run `python -m unittest -v` in the project folder to check event order, waits, matching, repeatability and input handling.

## Scope and interpretation

An accepted parcel visits identification, optional replacement labeling, sorting and shelving. Both paths merge at sorting. Ready means shelving is complete with immediate notification. Recipient arrivals and collection are separate processes outside this boundary. The five-person warm-up illustrates a separate single counter.

The course Case Background §§2.1–2.3 gives a 600-parcel expected day with arrivals of 120/hour and then 45/hour, plus one-sixth relabeling. Conceptual System Design §11 supplies identification at 120/hour and A0/A90 sorting rates of 80/90 per hour. Queueing Study Q10 v1.1 §Q10.2 supplies the warm-up. All necessary values appear here.

The stochastic arrivals, exponential service, independent routing, dedicated relabeling at 30/hour, shelving capacity, staffing alternatives and readiness threshold are teaching assumptions. This offline simulation uses no measured live feed. Each day starts empty with unlimited queues. At hour ten arrivals stop and all remaining jobs finish. Very low capacities can yield large overtime. Daily means receive equal weight. The results compare matched days using identical parcel workloads. The approximate 95% interval uses the standard error of independent daily paired differences and is shown for at least 30 days. It describes simulation error under these assumptions.

The sample CSVs use the 40-minute diagnostic. Station waiting is reported per accepted parcel, including zero for a skipped station. Peak counts exclude parcels in service. In visits.csv timestamps are minutes from 08:00. The label A90+S in the fixed examples means two shelving workers with sorting at 90/hour.