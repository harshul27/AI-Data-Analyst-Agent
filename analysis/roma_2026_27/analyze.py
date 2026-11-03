import csv, collections
rows=list(csv.DictReader(open('goals_conceded.csv')))
n=len(rows); print('goals conceded all comps:',n)
b=collections.Counter()
for r in rows:
    m=int(r['minute'])
    b['0-15' if m<=15 else '16-30' if m<=30 else '31-45' if m<=45 else '46-60' if m<=60 else '61-75' if m<=75 else '76-90+']+=1
for k in ['0-15','16-30','31-45','46-60','61-75','76-90+']: print(f'  {k:7}{b[k]:3} ({b[k]/n:.0%})')
print('46-50 window:',sum(46<=int(r['minute'])<=50 for r in rows))
st=collections.Counter()
for r in rows:
    a,o=map(int,r['score_before_roma_first'].split('-'))
    st['leading' if a>o else 'level' if a==o else 'trailing']+=1
print('game state when conceded:',dict(st))
for gk in ['Svilar','Gollini','Vasquez']: print(gk, sum(r['roma_gk']==gk for r in rows))
late_pre=sum(int(r['minute'])>75 and r['date']<'2026-10-11' for r in rows)
late_post=sum(int(r['minute'])>75 and r['date']>='2026-10-11' for r in rows)
print('76+ goals before 11 Oct (6 games):',late_pre,' from 11 Oct (8 games):',late_post)
