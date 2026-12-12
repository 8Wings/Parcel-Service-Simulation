"""Finite-storage parcel center. Run python advanced.py --help. Times in minutes."""
import argparse
import csv
import math
import random
import statistics as stats
from collections import deque
from heapq import heappop, heappush
from itertools import count
from pathlib import Path
from parcel_network import workload

POLICIES = ('baseline', 'sort', 'shelf', 'flex')

def simulate_day(seed, policy='baseline', slots=160, pickup=120, outage=0,
                 threshold=40, jobs=None, trace=None):
    """Run one empty-start day and drain. Every service completion is an event."""
    if policy not in POLICIES or slots < 1 or pickup < 0 or outage < 0:
        raise ValueError('Invalid policy, capacity or duration')
    if jobs is None:
        jobs = workload(seed)
    if not jobs:
        raise ValueError('At least one parcel is needed')
    # Draw work before any staffing decision. The same parcel has the same
    # pickup delay and collection work under every policy.
    rng = random.Random('pickup-'+str(seed))
    delays = [rng.expovariate(1)*pickup for _ in jobs]
    collection = [rng.expovariate(100/60) for _ in jobs]
    rates = dict(Identify=120, Relabel=30, Sort=80, Shelve=75, Collect=100)
    lines = {s: deque() for s in rates}
    free = {s: True for s in rates}
    helper_free = policy != 'baseline'
    calendar, serial = [], count()
    reserved = peak = 0
    ready, exits, shelf_wait = {}, {}, []
    def push(t, kind, i, k, worker=''):
        # Complete all simultaneous work before assigning any new jobs.
        heappush(calendar, (t, next(serial), kind, i, k, worker))
    for i, (arrival, route) in enumerate(jobs):
        push(arrival, 'enter', i, 0)
    if outage:
        push(60+outage, 'repair', -1, -1)

    def station(i, k):
        return 'Collect' if k == len(jobs[i][1]) else jobs[i][1][k][0]

    def eligible(s):
        if s == 'Shelve' and reserved >= slots:
            return False
        if s == 'Sort' and 60 <= now < 60+outage:
            return False
        return bool(lines[s])

    def start(s, worker):
        nonlocal reserved, peak, helper_free
        i, k, entered = lines[s].popleft()
        if worker == 'helper':
            helper_free = False
        else:
            free[s] = False
        if s == 'Shelve':
            reserved += 1
            peak = max(peak, reserved)
            shelf_wait.append(now-entered)
        service = collection[i] if s == 'Collect' else jobs[i][1][k][1]*60/rates[s]
        finish = now+service
        if s == 'Sort' and now < 60 < finish:
            finish += outage
        push(finish, 'finish', i, k, worker)
        if trace is not None:
            trace.append(dict(parcel=i+1,station=s,worker=worker,entered=entered,
                              start=now,finish=finish,wait=now-entered))

    def dispatch():
        for s in rates:
            if free[s] and eligible(s):
                start(s, s)
        if helper_free:
            choices = {'sort':['Sort'], 'shelf':['Shelve'],
                       'flex':['Sort','Shelve']}[policy]
            available = [s for s in choices if eligible(s)]
            if available:
                start(max(available, key=lambda s:len(lines[s])), 'helper')

    while calendar:
        now = calendar[0][0]
        while calendar and calendar[0][0] == now:
            _, _, event, i, k, worker = heappop(calendar)
            if event == 'repair':
                continue
            s = station(i,k)
            if event == 'enter':
                lines[s].append((i,k,now))
                continue
            if worker == 'helper':
                helper_free = True
            else:
                free[s] = True
            if s == 'Collect':
                reserved -= 1
                exits[i] = now
            elif s == 'Shelve':
                ready[i] = now
                push(now+delays[i], 'enter', i, k+1)
            else:
                push(now, 'enter', i, k+1)
        dispatch()
        assert 0 <= reserved <= slots
    assert len(ready)==len(exits)==len(jobs) and reserved==0
    assert all(free.values()) and not any(lines.values())
    elapsed = [ready[i]-a for i,(a,_) in enumerate(jobs)]
    late = sum(t>threshold for t in elapsed)
    return dict(seed=seed,policy=policy,parcels=len(jobs),
                ready_min=stats.mean(elapsed),late_pct=100*late/len(jobs),
                late_count=late,peak_slots=peak,shelf_wait_min=stats.mean(shelf_wait),
                collected_min=stats.mean(exits[i]-a for i,(a,_) in enumerate(jobs)),
                uncollected_at_close=sum(t>600 for t in exits.values()))

def run(args):
    rows=[]
    for seed in range(args.seed,args.seed+args.days):
        jobs=workload(seed)
        for policy in POLICIES:
            trace=[] if args.trace and seed==args.seed and policy=='flex' else None
            row=simulate_day(seed,policy,args.slots,args.pickup,args.outage,
                             args.threshold,jobs,trace)
            row['cost']=args.penalty*row['late_count']+(policy!='baseline')*args.staff_cost
            row.update(slots=args.slots,pickup=args.pickup,outage=args.outage,
                       threshold=args.threshold,limit=args.limit,staff_cost=args.staff_cost,penalty=args.penalty)
            rows.append(row)
            if trace is not None:
                save(args.trace,trace)
    save(args.output,rows)
    feasible=[]
    print('Policy      Ready min   Late %   Peak slots   Shelf wait   Cost/day   Pass')
    for index,policy in enumerate(POLICIES):
        group=rows[index::4]
        ready,late,peak,wait,cost=[stats.mean(x[k] for x in group)
                                  for k in ['ready_min','late_pct','peak_slots','shelf_wait_min','cost']]
        ok=late<=args.limit
        if ok:
            feasible.append((cost,policy))
        print(f'{policy:10} {ready:10.2f} {late:8.2f} {peak:12.2f} {wait:12.2f} {cost:10.2f}   {ok}')
    print('Lowest mean modeled cost among passing policies:',
          ', '.join(p for c,p in feasible if c==min(feasible)[0]) or 'none')
    for index,policy in enumerate(POLICIES[1:],1):
        diffs=[a['ready_min']-b['ready_min'] for a,b in zip(rows[::4],rows[index::4])]
        gain=stats.mean(diffs)
        half=1.96*stats.stdev(diffs)/math.sqrt(args.days) if args.days>=30 else None
        print(policy,'minutes saved vs baseline',round(gain,2),
              f'approximate 95% interval [{gain-half:.2f}, {gain+half:.2f}]' if half is not None else '(use 30+ days for interval)')
    print('Saved',args.output)

def save(path,rows):
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    for key,default,help_text in [('days',100,'matched days'),('seed',4555,'first seed'),
        ('slots',160,'shelf capacity'),('pickup',120.0,'mean pickup delay in minutes'),
        ('outage',0.0,'sorting downtime from minute 60'),('threshold',40.0,'readiness minutes'),
        ('limit',20.0,'maximum mean daily late percent'),('staff-cost',250.0,'daily helper charge'),
        ('penalty',5.0,'cost per late parcel')]:
        parser.add_argument('--'+key,type=type(default),default=default,help=help_text)
    parser.add_argument('--output',type=Path,default=Path('advanced_daily.csv'))
    parser.add_argument('--trace',type=Path,help='first flex day visit CSV')
    a=parser.parse_args()
    if a.days<1 or a.slots<1 or not 0<=a.limit<=100 or any(not math.isfinite(v) or v<0 for v in vars(a).values() if isinstance(v,float)):
        parser.error('Use positive days and slots, a percentage from 0 to 100 and finite nonnegative inputs.')
    if a.trace and a.trace.resolve()==a.output.resolve():
        parser.error('Use separate results and trace files.')
    for path in [a.output,a.trace]:
        if path and path.suffix.lower()!='.csv':
            parser.error('Use CSV output files.')
    run(a)
