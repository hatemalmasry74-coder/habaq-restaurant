#!/bin/bash
# usage: run.sh script name  -> retries login timeouts; on paidAmountExceeds retry amount-0.01
cd "$(dirname "$0")/.."
s=$1; n=$2; f=unitfix/$n.json
for i in 1 2 3; do
  timeout 400 node $s $f > unitfix/$n.log 2>&1
  if grep -q 'RESP 201' unitfix/$n.log; then echo "$n OK"; grep -o '"invoiceNumber":"[^"]*"' unitfix/$n.log|head -1; exit 0; fi
  if grep -q 'paidAmountExceeds' unitfix/$n.log; then
    a=$(grep -o 'auto amount [0-9.]*' unitfix/$n.log|awk '{print $3}'); na=$(python3 -c "print(round($a-0.01,2))")
    python3 -c "import json;d=json.load(open('$f'));d['amount']=$na;json.dump(d,open('$f','w'),ensure_ascii=False)"; echo "$n retry amount $na"
  fi
  if grep -q 'RESP 4' unitfix/$n.log && ! grep -q paidAmountExceeds unitfix/$n.log; then echo "$n FAIL"; grep 'RESP' unitfix/$n.log|cut -c1-300; exit 1; fi
  sleep 15
done
echo "$n GAVEUP"; grep -v google unitfix/$n.log | tail -5 | cut -c1-200; exit 1
