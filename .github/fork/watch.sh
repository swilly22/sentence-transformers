#!/bin/bash
# FORK ONLY: native stacks of any DDP child alive for more than 60 s (a normal one lives ~7 s)
seen=" "
while true; do
  sleep 15
  for p in $(pgrep -f spawn_main); do
    age=$(ps -o etimes= -p "$p" 2>/dev/null | tr -d ' ')
    [ -n "$age" ] && [ "$age" -gt 60 ] || continue
    case "$seen" in *" $p "*) continue;; esac
    seen="$seen$p "
    echo "=== NATIVE DUMP pid $p age ${age}s"
    sudo "$(command -v py-spy)" dump --native --pid "$p" 2>&1 | head -120
    echo "=== END DUMP $p"
  done
done
