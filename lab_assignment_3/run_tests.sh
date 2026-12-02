#!/bin/bash
cd "$(dirname "$0")"
mkdir -p out
J='-H "Content-Type: application/json"'
run() {
  f=$1; shift
  for c in "$@"; do echo "\$ $c"; eval "$c" 2>&1; echo; done > out/$f.txt
}

run p1 "curl -s -i -X POST localhost:3001/api/products $J -d '{\"name\":\"Mouse\",\"price\":\"25.5\",\"description\":\"Wireless mouse\"}' | sed -n '1p;\$p'" \
  "curl -s -i -X POST localhost:3001/api/products $J -d '{\"name\":\"Mouse\",\"price\":\"-5\",\"description\":\"Wireless mouse\"}' | sed -n '1p;\$p'" \
  "curl -s -i -X POST localhost:3001/api/products $J -d '{\"name\":\"\",\"price\":\"abc\",\"description\":\"\"}' | sed -n '1p;\$p'"
run p2 "curl -s localhost:3002/api/posts"
run p3 "curl -s 'localhost:3003/api/weather?city=London'" "curl -s 'localhost:3003/api/weather?city=Karachi'" \
  "curl -s 'localhost:3003/api/weather?city=Notacity123'" "curl -s 'localhost:3003/api/weather'"
run p4 "curl -s localhost:3004/" "curl -s localhost:3004/post/2" "curl -s -o /dev/null -w 'HTTP %{http_code}\n' localhost:3004/post/99" \
  "curl -s localhost:3004/contact" "curl -s -X POST localhost:3004/contact -d 'name=Sara&email=sara@example.com&message=Nice+blog'"
run p5 "curl -s localhost:3005/products" "curl -s localhost:3005/products/2" "curl -s -i localhost:3005/products/99 | sed -n '1p;\$p'" \
  "curl -s -i -X POST localhost:3005/products $J -d '{\"name\":\"Keyboard\",\"price\":45}' | sed -n '1p;\$p'" \
  "curl -s -i -X POST localhost:3005/products $J -d '{\"name\":\"Bad\",\"price\":-1}' | sed -n '1p;\$p'" \
  "curl -s -X PUT localhost:3005/products/2 $J -d '{\"name\":\"Smartphone\",\"price\":649}'" \
  "curl -s -X DELETE localhost:3005/products/1" "curl -s localhost:3005/products"
run p6 "curl -s 'localhost:3006/search?term=desk'" "curl -s 'localhost:3006/search?term=desk&category=furniture'" \
  "curl -s 'localhost:3006/search?category=electronics'" "curl -s -i 'localhost:3006/search?term=piano' | sed -n '1p;\$p'"
run p7 "curl -s localhost:3007/" "curl -s localhost:3007/about" "curl -s localhost:3007/services"
run p8 "curl -s -G localhost:3008/register-get/result --data-urlencode 'name=Ali Khan' --data-urlencode 'email=ali@mail.com' --data-urlencode 'password=secret' -w '\nURL used: %{url_effective}\n'" \
  "curl -s -X POST localhost:3008/register -d 'name=Ali Khan&email=ali@mail.com&password=secret'"

C=/tmp/cart.txt; rm -f $C
run p9 "curl -s -c $C -b $C -X POST localhost:3009/cart/add -d 'item=Apple'" "curl -s -c $C -b $C -X POST localhost:3009/cart/add -d 'item=Bread'" \
  "curl -s -c $C -b $C localhost:3009/cart" "curl -s localhost:3009/cart" "curl -s -c $C -b $C -X POST localhost:3009/cart/clear" \
  "curl -s -c $C -b $C -X POST localhost:3009/cart/add -d 'item=Milk'" "curl -s -c $C -b $C localhost:3009/cart" \
  "curl -s -c $C -b $C -X POST localhost:3009/logout" "curl -s -c $C -b $C localhost:3009/cart"

A=/tmp/admin.txt; G=/tmp/guest.txt; rm -f $A $G
run p10 "curl -s -i localhost:3010/admin/reports | sed -n '1p;\$p'" \
  "curl -s -c $G -b $G -X POST localhost:3010/login $J -d '{\"username\":\"guest1\",\"role\":\"guest\"}'" "curl -s -i -b $G localhost:3010/admin/reports | sed -n '1p;\$p'" \
  "curl -s -c $A -b $A -X POST localhost:3010/login $J -d '{\"username\":\"boss\",\"role\":\"admin\"}'" "curl -s -i -b $A localhost:3010/admin/reports | sed -n '1p;\$p'"

cmds=()
for n in 1 2 3 4 5 6 7 8; do cmds+=("curl -s -o /dev/null -w 'request $n -> HTTP %{http_code}\n' 'localhost:3011/search'"); done
cmds+=("sleep 10; curl -s -o /dev/null -w 'after waiting 10 seconds -> HTTP %{http_code}\n' 'localhost:3011/search'" "curl -s localhost:3011/")
run p11 "${cmds[@]}"
