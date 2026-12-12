"""Compare matched disrupted days with and without a full-rate standby sorter."""
import argparse
import csv
import math
from statistics import mean, stdev
from advanced import simulate_day, workload

def compare(seed, repair, switch, slots, charge):
    jobs = workload(seed)
    def run(stop):
        return simulate_day(seed, 'flex', slots=slots, outage=stop, jobs=jobs)
    before = run(repair)
    after = run(min(repair, switch))
    saved = 5 * (before['late_count'] - after['late_count'])
    return dict(seed=seed, repair=repair, switch=switch, slots=slots,
                before_min=before['ready_min'], after_min=after['ready_min'],
                before_pct=before['late_pct'], after_pct=after['late_pct'],
                savings=saved, net=saved-charge)

def main():
    parser = argparse.ArgumentParser(description=__doc__,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    for name, default, help_text in [
        ('days',100,'simulated disrupted days'),('seed',4555,'first seed'),
        ('slots',160,'shelf slots'),('repair',30.,'main repair minutes'),
        ('switch',10.,'minutes until full capacity on spare'),
        ('charge',200.,'activation cost per incident'),
        ('incidents',12,'example events per year on separate days'),
        ('annual',3000.,'example annual fixed cost')]:
        parser.add_argument('--'+name,type=type(default),default=default,help=help_text)
    parser.add_argument('--output',default='recovery.csv')
    a=parser.parse_args()
    if min(a.days,a.slots)<1 or a.incidents<0 or any(
            not math.isfinite(v) or v<0 for v in [a.repair,a.switch,a.charge,a.annual]):
        parser.error('Check capacities, counts, durations and costs.')
    if not a.output.lower().endswith('.csv'):
        parser.error('Choose a CSV output file.')
    rows=[compare(i,a.repair,a.switch,a.slots,a.charge)
          for i in range(a.seed,a.seed+a.days)]
    with open(a.output,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    def avg(key):
        return mean(r[key] for r in rows)
    for case in ['before','after']:
        pct=avg(case+'_pct')
        print(case, f"{avg(case+'_min'):.2f} min, {pct:.2f}% late",
              'PASS' if pct<=20 else 'FAIL')
    print(f"Gross per incident ${avg('savings'):.2f}, net before fixed cost ${avg('net'):.2f}")
    print(f"Annual net ${a.incidents*avg('net')-a.annual:.2f}")
    if a.days>=30:
        h=1.96*stdev(r['net'] for r in rows)/math.sqrt(a.days)
        print(f"Approx. 95% interval for mean net per incident before fixed cost [{avg('net')-h:.2f}, {avg('net')+h:.2f}]")
    print('Saved',a.output)

if __name__=='__main__':
    main()
