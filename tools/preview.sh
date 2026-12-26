#!/bin/bash
# Render built pages and check their layout.   tools/preview.sh OUTDIR an-naba al-asr …
# Prints whether anything overflows on a phone, and saves OUTDIR/NAME-top.png, NAME-1..4.png (light) and NAME-dark.png
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; P="$(cd "$(dirname "$0")/.." && pwd)"
O="$1"; shift; mkdir -p "$O"; O="$(cd "$O" && pwd)"
for f in "$@"; do
  Z="$(mktemp -d)"
  cat > "$Z/f.html" <<H
<body style='margin:0'><iframe id=a src="$Z/p.html" style='width:1200px;height:900px;border:0'></iframe><iframe id=b src="$Z/p.html" style='width:375px;height:900px;border:0'></iframe><script>onload=()=>setTimeout(()=>{let r=[a,b].map((i,k)=>{let w=k?375:1200,d=i.contentDocument,E=[...d.querySelectorAll('body *')].filter(e=>!e.closest('svg')&&e.getBoundingClientRect().right>w+1);return (k?'phone':'desktop')+' overflow '+E.length+(E[0]?' first: '+E[0].tagName+' '+E[0].textContent.slice(0,40):'')+', height '+Math.round(d.querySelector('footer').getBoundingClientRect().bottom)});document.title=r.join(' | ')},1200)</script>
H
  sed 's/<html lang="en"/<html lang="en" data-theme="light"/' "$P/$f.html" > "$Z/p.html"; sed 's/<html lang="en"/<html lang="en" data-theme="dark"/' "$P/$f.html" > "$Z/d.html"
  G=(--headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --user-data-dir="$Z/c" --virtual-time-budget=6000)
  T="$("$C" "${G[@]}" --window-size=1700,900 --dump-dom "file://$Z/f.html" 2>/dev/null | grep -o '<title>[^<]*' | cut -c8-)"
  echo "$f: ${T:-NO RESULT}"
  H="$(echo "$T" | sed 's/ |.*//; s/.*height //')"; H="${H:-8000}"
  "$C" "${G[@]}" --window-size=1200,$H --screenshot="$Z/l.png" "file://$Z/p.html" >/dev/null 2>&1
  "$C" "${G[@]}" --window-size=700,1400 --screenshot="$O/$f-dark.png" "file://$Z/d.html" >/dev/null 2>&1
  sips -c 700 1200 --cropOffset 1 0 "$Z/l.png" --out "$O/$f-top.png" >/dev/null
  i=0; while [ $((i*2400)) -lt "$H" ]; do n=$((H-i*2400)); [ $n -gt 2400 ] && n=2400; sips -c $n 1200 --cropOffset $((i*2400+1)) 0 "$Z/l.png" --out "$O/$f-$((i+1)).png" >/dev/null; i=$((i+1)); done
  rm -rf "$Z"
done
