"""Print sources to read.  python3 tools/show.py en,mukhtasar 78   |   python3 tools/show.py kathir 2:255-257   |   python3 tools/show.py find "exact words" kathir 2"""
import sys, re
import build as b
if sys.argv[1]=="find":
  _,_,w,k,s=sys.argv; seen=set()
  for a,t in b.tafsir(int(s),k).items():
    if t in seen: continue
    seen.add(t)
    for m in re.finditer(re.escape(b.norm(w)),t,re.I): print(f"[{k} {s}:{a}] …{t[max(0,m.start()-250):m.end()+350]}…\n")
  sys.exit()
ks=sys.argv[1].split(",")
for arg in sys.argv[2:]:
  s,_,rng=arg.partition(':'); s=int(s); lo,_,hi=rng.partition('-'); lo=int(lo or 1); hi=int(hi or (lo if rng else 999))
  if lo>1:
    # Start at the entry that covers the first verse, even if it is filed under an earlier one.
    print(f'(tafsir entries filed under earlier verses are included when they cover {s}:{lo})')
  if "en" in ks:
    for n,(t,f) in b.english(s).items():
      if not lo<=n<=hi: continue
      print(s,n,t,"| NOTE:",f)
  for k in ks:
    if k=="en": continue
    try: d=b.tafsir(s,k)
    except b.Problem as e: print(e); continue
    seen=set()
    st=max([a for a,t in d.items() if t and a<=lo] or [1])
    for a,t in d.items():
      if not st<=a<=hi: continue
      if t and t not in seen: seen.add(t); print(f"\n[{k} {s}:{a}]",t)
