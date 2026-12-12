"""Parcel network lab. Python 3.9+ with no third-party packages. Time in minutes."""
from collections import deque
from heapq import heappush, heappop
from itertools import count
from random import Random
from statistics import mean, stdev
from math import sqrt
import csv

def workload(seed, peak=120, later=45, fraction=1/6):
    """Generate all inputs before running either design so each parcel is matched."""
    rng = Random(seed)
    jobs = []
    for begin, end, rate in [(0, 120, peak), (120, 600, later)]:
        t = begin
        while True:
            t += rng.expovariate(rate / 60)
            if t >= end:
                break
            route = ['Identify']
            if rng.random() < fraction:
                route.append('Relabel')
            route += ['Sort', 'Shelve']
            # Unit-mean exponential work, later scaled by each station's rate.
            jobs.append((t, [(s, rng.expovariate(1)) for s in route]))
    return jobs

def simulate(jobs, sort_rate=80, shelf_servers=1, shelf_rate=100,
             identify=120, relabel=30, threshold=40):
    """Empty start, unlimited FIFO buffers, stop arrivals at closing, then drain."""
    rates = dict(Identify=identify, Relabel=relabel, Sort=sort_rate, Shelve=shelf_rate)
    capacity = dict(Identify=1, Relabel=1, Sort=1, Shelve=shelf_servers)
    assert all(r > 0 for r in rates.values()) and isinstance(shelf_servers,int) and shelf_servers > 0
    queues = {s: deque() for s in rates}
    busy = dict.fromkeys(rates, 0)
    peak = dict.fromkeys(rates, 0)
    calendar, visits, ready = [], [], {}
    serial = count()
    def schedule(time, event, parcel, step):
        # At a tie a finish precedes an entry. Serial order resolves other ties.
        heappush(calendar, (time, 0 if event == 'finish' else 1,
                            next(serial), event, parcel, step))
    for i, (arrival, route) in enumerate(jobs):
        schedule(arrival, 'enter', i, 0)
    while calendar:
        now, _, _, event, i, k = heappop(calendar)
        route = jobs[i][1]
        station = route[k][0]
        line = queues[station]
        if event == 'enter':
            line.append((i, k, now))
        else:
            busy[station] -= 1
            if k + 1 == len(route):
                ready[i] = now
            else:
                schedule(now, 'enter', i, k + 1)
        while line and busy[station] < capacity[station]:
            j, step, entered = line.popleft()
            work = jobs[j][1][step][1]
            finish = now + work * 60 / rates[station]
            busy[station] += 1
            visits.append(dict(parcel=j+1, station=station, entered=entered,
                               start=now, finish=finish, wait=now-entered))
            schedule(finish, 'finish', j, step)
        peak[station] = max(peak[station], len(line))
    assert len(ready) == len(jobs) and not any(busy.values()) and not any(queues.values())
    elapsed = [ready[i]-job[0] for i, job in enumerate(jobs)]
    assert abs(sum(elapsed)-sum(v['finish']-v['entered'] for v in visits)) < 1e-6
    result = dict(parcels=len(jobs), mean_minutes=mean(elapsed),
                  over_threshold_pct=100*sum(t>threshold for t in elapsed)/len(jobs),
                  unfinished_at_close=sum(t>600 for t in ready.values()),
                  minutes_after_close=max(0,max(ready.values())-600))
    for s in rates:
        result[s+'_wait'] = sum(v['wait'] for v in visits if v['station']==s)/len(jobs)
        result[s+'_peak'] = peak[s]
    return result, visits

def experiment(days=100, seed=4555, shelf_rate=100):
    """Each pair shares one workload. Different days use independent seeds."""
    rows = []
    for day in range(days):
        jobs = workload(seed+day)
        for design, rate, servers in [('A0',80,1), ('A90',90,1), ('A90+S',90,2)]:
            result, _ = simulate(jobs, rate, servers, shelf_rate)
            rows.append(dict(seed=seed+day, design=design, **result))
    return rows

def report(rows):
    groups = {d:[r for r in rows if r['design']==d] for d in ['A0','A90','A90+S']}
    for d, group in groups.items():
        print(d, {k:round(mean(r[k] for r in group),3) for k in group[0] if k not in ('seed','design')})
    for a,b in [('A0','A90'),('A90','A90+S')]:
        delta = [x['mean_minutes']-y['mean_minutes'] for x,y in zip(groups[a],groups[b])]
        half = 1.96*stdev(delta)/sqrt(len(delta))
        print(a,'to',b,'minutes saved, approximate 95% interval',
              [round(x,3) for x in (mean(delta),mean(delta)-half,mean(delta)+half)])

def save(name, rows):
    with open(name,'w',newline='',encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)

if __name__ == '__main__':
    rows = experiment()
    report(rows)
    save('daily_results.csv', rows)
    save('visits.csv', simulate(workload(4555))[1])
