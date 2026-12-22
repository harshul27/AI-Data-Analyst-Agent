"""Builds feature.html from matches.csv and goals_conceded.csv; prints every headline figure."""
import csv
from collections import Counter

M = list(csv.DictReader(open('matches.csv')))
G = list(csv.DictReader(open('goals_conceded.csv')))
res = lambda m: 'W' if int(m['gf']) > int(m['ga']) else 'D' if m['gf'] == m['ga'] else 'L'
pts = {'W': 3, 'D': 1, 'L': 0}

led = [m for m in M if m['led'] == '1']
elite = [m for m in led if m['ucl_club'] == '1']
rest = [m for m in led if m['ucl_club'] == '0']
won = lambda s: sum(res(m) == 'W' for m in s)
blown = [m for m in led if res(m) != 'W']
dropped = sum(3 - pts[res(m)] for m in blown)
serie = [m for m in M if m['comp'] == 'SerieA']
ucl = [m for m in M if m['comp'] == 'UCL']
n = len(G)
mins = [int(g['minute']) for g in G]
after_ht = sum(46 <= x <= 50 for x in mins)
late = sum(x > 75 for x in mins)
ahead = sum(int(g['score_before_roma_first'].split('-')[0]) > int(g['score_before_roma_first'].split('-')[1]) for g in G)

# cross-checks against published league tables
assert sum(pts[res(m)] for m in serie) == 33 and len(serie) == 16
assert sum(pts[res(m)] for m in ucl) == 6 and len(ucl) == 6
assert sum(int(m['ga']) for m in M) == n

# goals in the five dropped-lead matches: (minute, 'R' Roma / 'O' opponent)
T = [('Fenerbahçe', 'away · CL · 10 Sep', '1–1', 'R39 O48'),
     ('Inter', 'home · Serie A · 19 Sep', '2–2', 'R6 R37 O47 O79'),
     ('Real Madrid', 'home · CL · 14 Oct', '3–4', 'R20 O25 R51 R57 O82 O85 O90'),
     ('Manchester United', 'away · CL · 3 Nov', '2–3', 'R11 R18 O58 O83 O86'),
     ('Paris Saint-Germain', 'away · CL · 25 Nov', '2–2', 'R5 O31 O62 R78')]

def timeline(goals):
    ev = [(int(t[1:]), 1 if t[0] == 'R' else -1) for t in goals.split()]
    X = lambda m: 30 + m * 3.0
    Y = lambda d: 70 - d * 24
    d, last, segs, lead = 0, 0, [], 0
    for m, s in ev + [(90, 0)]:
        segs.append((last, m, d))
        if d > 0: lead += m - last
        d += s; last = m
    o = ['<svg viewBox="0 0 320 138" role="img">']
    for v, lab in ((2, '+2'), (1, '+1'), (0, '0'), (-1, '−1')):
        o.append(f'<line class="{"zero" if v == 0 else "grid"}" x1="30" x2="300" y1="{Y(v)}" y2="{Y(v)}"/><text x="22" y="{Y(v)+4}" text-anchor="end">{lab}</text>')
    for m, lab in ((0, "0′"), (45, 'HT'), (90, "90′")):
        o.append(f'<text x="{X(m)}" y="134" text-anchor="middle">{lab}</text>')
    o.append(f'<line class="grid" x1="{X(45)}" x2="{X(45)}" y1="14" y2="120"/>')
    prev = None
    for a, b, d in segs:
        cls = 'up' if d > 0 else 'down' if d < 0 else 'level'
        if d: o.append(f'<rect class="{cls} fill" x="{X(a)}" width="{X(b)-X(a)}" y="{min(Y(d), Y(0))}" height="{abs(Y(d)-Y(0))}"/>')
        if prev is not None: o.append(f'<line class="step" x1="{X(a)}" x2="{X(a)}" y1="{Y(prev)}" y2="{Y(d)}"/>')
        o.append(f'<line class="step" x1="{X(a)}" x2="{X(b)}" y1="{Y(d)}" y2="{Y(d)}"/>')
        prev = d
    for m, s in ev:
        o.append(f'<circle class="{"up" if s > 0 else "down"}" cx="{X(m)}" cy="{Y(sum(q for t, q in ev if t <= m))}" r="5"><title>{m}′ {"Roma goal" if s > 0 else "Opponent goal"}</title></circle>')
    return ''.join(o) + '</svg>', lead

cards, total_lead = [], 0
for name, meta, score, goals in T:
    svg, lead = timeline(goals); total_lead += lead
    ro = ', '.join(t[1:] + '′' for t in goals.split() if t[0] == 'R')
    op = ', '.join(t[1:] + '′' for t in goals.split() if t[0] == 'O')
    cards.append(f'<article><header><h3>{name}</h3><b>{score}</b></header><p class="meta">{meta}</p>{svg}<p class="meta">Roma {ro} · Them {op}</p><p><strong>{lead}′</strong> in front</p></article>')

def cell(m):
    r = res(m)
    k = 'none' if m['led'] == '0' else 'held' if r == 'W' else 'lost'
    d = f"{m['date'][8:]}/{m['date'][5:7]}"
    return f'<li class="{k}" title="{d} {m["opponent"]} {m["gf"]}–{m["ga"]}"><b>{r}</b><span>{m["opponent"]}</span><em>{m["gf"]}–{m["ga"]}</em></li>'

def squares(s):
    return ''.join(f'<i class="{"held" if res(m) == "W" else "lost"}" title="{m["opponent"]} {m["gf"]}–{m["ga"]}">{res(m)}</i>' for m in sorted(s, key=lambda m: res(m) != 'W'))

bins = Counter(min((x - 1) // 5, 17) for x in mins)
top = max(bins.values())
hist = ['<svg viewBox="0 0 652 210" role="img" aria-label="Goals conceded in five-minute bands">']
for v in range(1, top + 1):
    hist.append(f'<line class="grid" x1="26" x2="636" y1="{170-v*26}" y2="{170-v*26}"/><text x="18" y="{174-v*26}" text-anchor="end">{v}</text>')
for i in range(18):
    v, x = bins[i], 28 + i * 33.8
    cls = 'down' if i == 9 else 'soft'
    if v:
        hist.append(f'<rect class="{cls}" x="{x}" y="{170-v*26}" width="30" height="{v*26}" rx="3"><title>{i*5+1}–{i*5+5}′: {v}</title></rect><text x="{x+15}" y="{164-v*26}" text-anchor="middle">{v}</text>')
for m in (0, 15, 30, 45, 60, 75, 90):
    hist.append(f'<text x="{28+m/5*33.8}" y="188" text-anchor="middle">{m}′</text>')
hist.append('<line class="zero" x1="26" x2="636" y1="170" y2="170"/></svg>')

last4 = M[-4:]
facts = dict(led=len(led), of=len(M), rest_won=won(rest), rest=len(rest), elite_won=won(elite), elite=len(elite),
             blown=len(blown), dropped=dropped, conceded=n, after_ht=after_ht, late=late, ahead=ahead, lead_minutes=total_lead,
             last4_gf=sum(int(m['gf']) for m in last4), last4_ga=sum(int(m['ga']) for m in last4))
print(facts)

page = open('template.html').read()
for k, v in facts.items():
    page = page.replace('{{%s}}' % k, str(v))
page = (page.replace('{{elite_sq}}', squares(elite)).replace('{{rest_sq}}', squares(rest))
        .replace('{{cards}}', ''.join(cards)).replace('{{ribbon}}', ''.join(map(cell, M))).replace('{{hist}}', ''.join(hist))
        .replace('{{late_pct}}', str(round(100 * late / n))).replace('{{ht_pct}}', str(round(100 * after_ht / n))))
assert '{{' not in page
open('feature.html', 'w').write(page)
