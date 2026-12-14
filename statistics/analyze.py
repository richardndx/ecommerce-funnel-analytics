"""User-level historical funnel inference and prospective power planning.
Run from repository root: python statistics/analyze.py user_events.csv
Python 3.10+, standard library only.
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from math import ceil, sqrt, erfc
from statistics import NormalDist

Z = NormalDist().inv_cdf(.975)
WINDOW = timedelta(hours=24)


def timestamp(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t.astimezone(timezone.utc)


def wilson(k, n):
    if not 0 <= k <= n or n == 0:
        raise ValueError('Expected 0 <= successes <= positive sample size')
    p = k / n
    d = 1 + Z**2 / n
    center = (p + Z**2 / (2*n)) / d
    half = Z * sqrt(p*(1-p)/n + Z**2/(4*n*n)) / d
    return max(0, center-half), min(1, center+half)


def compare(a, na, b, nb):
    """A minus B: pooled two-proportion z test, Newcombe 95% difference CI."""
    pa, pb = a/na, b/nb
    la, ua = wilson(a, na)
    lb, ub = wilson(b, nb)
    pooled = (a+b)/(na+nb)
    expected = [na*pooled, na*(1-pooled), nb*pooled, nb*(1-pooled)]
    if min(expected) < 5:
        raise ValueError('Normal approximation inadequate; use an exact test')
    se = sqrt(pooled*(1-pooled)*(1/na+1/nb))
    d = pa-pb
    return {'difference': d, 'ci95': [d-sqrt((pa-la)**2+(ub-pb)**2),
                                      d+sqrt((ua-pa)**2+(pb-lb)**2)],
            'z': d/se, 'p_value': erfc(abs(d/se)/sqrt(2))}


def sample_size(baseline, mde, alpha=.05, power=.8):
    """Equal allocation, two-sided normal approximation, no attrition inflation."""
    p1, p2 = baseline, baseline+mde
    if not (0 < p1 < p2 < 1 and 0 < alpha < 1 and .5 < power < 1):
        raise ValueError('Invalid power inputs')
    avg = (p1+p2)/2
    za = NormalDist().inv_cdf(1-alpha/2)
    zb = NormalDist().inv_cdf(power)
    return ceil((za*sqrt(2*avg*(1-avg)) + zb*sqrt(p1*(1-p1)+p2*(1-p2)))**2/mde**2)


def load_cohort(path):
    events, seen = defaultdict(list), {}
    with open(path, newline='', encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            event_id = row['event_id']
            if not event_id or not row['user_id'] or not row['traffic_source']:
                raise ValueError('Missing identifier or channel')
            if event_id in seen:
                if seen[event_id] != row:
                    raise ValueError('Conflicting duplicate event_id: '+event_id)
                continue
            seen[event_id] = row
            events[row['user_id']].append((timestamp(row['event_date']), row['event_type'], row['traffic_source'], event_id))
    if not events:
        raise ValueError('Empty event log')
    end = max(e[0] for es in events.values() for e in es)
    cohort, missing, immature = [], 0, 0
    for user, es in sorted(events.items()):
        views = sorted(e for e in es if e[1] == 'page_view')
        if not views:
            missing += 1
            continue
        t, _, channel, _ = views[0]
        if t+WINDOW > end:
            immature += 1
            continue
        within = {e[1] for e in es if t <= e[0] <= t+WINDOW}
        cohort.append({'user_id': user, 'index': t, 'channel': channel,
                       'cart': int('add_to_cart' in within), 'buy': int('purchase' in within)})
    return cohort, {'unique_events':len(seen), 'users':len(events), 'missing_view':missing,
                    'immature':immature, 'observed_through':end.isoformat()}


def segment(cohort, history_path=None):
    """Only use history if it is independently verified complete before each index."""
    if history_path is None:
        return {'unknown': len(cohort)}
    first = {}
    with open(history_path, newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            t = timestamp(r['purchase_date'])
            u = r['user_id']
            first[u] = min(first.get(u, t), t)
    counts = defaultdict(lambda: {'n':0,'cart':0,'buy':0})
    for r in cohort:
        label = 'returning_customer' if r['user_id'] in first and first[r['user_id']] < r['index'] else 'no_prior_purchase'
        x = counts[label]
        x['n'] += 1; x['cart'] += r['cart']; x['buy'] += r['buy']
    return dict(counts)


def summarize(cohort):
    groups = defaultdict(lambda: {'n':0,'cart':0,'buy':0})
    for r in cohort:
        x = groups[r['channel']]
        x['n'] += 1; x['cart'] += r['cart']; x['buy'] += r['buy']
    return summarize_counts(dict(groups))


def summarize_counts(groups):
    result = {}
    for channel, x in sorted(groups.items()):
        result[channel] = dict(x)
        for metric in ('cart','buy'):
            result[channel][metric+'_rate'] = x[metric]/x['n']
            result[channel][metric+'_ci95'] = wilson(x[metric],x['n'])
    # Exploratory comparison selected from existing dashboard findings.
    a, b = groups['social'], groups['organic']
    test = compare(a['cart'],a['n'],b['cart'],b['n'])
    base = a['cart']/a['n']
    return {'channels':result, 'exploratory_social_minus_organic_cart':test,
            'experiment_design':{'baseline':base,'absolute_mde':.03,'alpha':.05,'power':.8,
            'n_per_arm':sample_size(base,.03)}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv_path')
    p.add_argument('--complete-purchase-history', help='CSV user_id,purchase_date; use only with independently verified complete prior history')
    p.add_argument('--output', default=None)
    args = p.parse_args()
    cohort, audit = load_cohort(args.csv_path)
    result = {'audit':audit, **summarize(cohort), 'customer_segments':segment(cohort,args.complete_purchase_history)}
    output = json.dumps(result, indent=2)
    if args.output:
        with open(args.output,'w',encoding='utf-8') as f: f.write(output+'\n')
    print(output)


if __name__ == '__main__':
    main()
