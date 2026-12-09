#!/usr/bin/env python3
"""Run the Microsoft IIS mixin's dashboard and alert queries against Mimir.

Each metrics source's queries run against the job of the exporter they are for:
the v0.32 source against windows_exporter v0.32.2, the pre-0.32 source against
Alloy's embedded exporter, and the default (both sources) against each.
A query counts as returning data when a range query over the last 15 minutes
returns at least one series.

$__interval is the panel's minimum interval when queries.json gives one, as in
Grafana, and 1m otherwise. The range query's step equals $__interval.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request

MIMIR = 'http://localhost:9009/prometheus/api/v1/query_range'
RUNS = [
    ('prometheus', 'integrations/iis-v032'),
    ('prometheus_pre_0_32', 'integrations/iis'),
    ('both', 'integrations/iis-v032'),
    ('both', 'integrations/iis'),
]
FIXED = {'__rate_interval': '2m', '__range': '15m'}
DEFAULT_INTERVAL = '1m'
UNITS = {'s': 1, 'm': 60, 'h': 3600}


def seconds(duration):
    return int(duration[:-1]) * UNITS[duration[-1]]


def substitute(expr, job, interval):
    def repl(m):
        name = m.group(1) or m.group(2)
        if name == 'job':
            return job
        if name == '__interval':
            return interval
        return FIXED.get(name, '.+')
    # Grafana variables start with a letter or underscore; "$1" in label_replace is left alone.
    return re.sub(r'\$\{([A-Za-z_]\w*)\}|\$([A-Za-z_]\w*)', repl, expr)


def series(expr, step):
    end = time.time()
    params = urllib.parse.urlencode({'query': expr, 'start': end - 900, 'end': end, 'step': str(step)})
    with urllib.request.urlopen(MIMIR + '?' + params, timeout=60) as r:
        body = json.load(r)
    if body.get('status') != 'success':
        return 'error: ' + body.get('error', '?')
    return len(body['data']['result'])


def main(path):
    queries = json.load(open(path))
    for source, job in RUNS:
        print('== metrics source %s, job %s' % (source, job))
        empty = 0
        for q in queries[source]:
            interval = q.get('interval', DEFAULT_INTERVAL)
            try:
                n = series(substitute(q['expr'], job, interval), seconds(interval))
            except Exception as e:  # report and keep going
                n = 'error: %s' % e
            if n == 0:
                empty += 1
            print('%-8s %-3s %s / %s' % (n, interval, q['dashboard'], q['panel']))
        print('Queries with no series: %d of %d' % (empty, len(queries[source])))


if __name__ == '__main__':
    main(sys.argv[1])
