#!/bin/bash
# the try-out page scrolling by itself in the simulator's Safari: sim.sh <port> <query>
cd "$(dirname "$0")/.."; node src/serve.mjs $1 > /tmp/sim-$1.txt & sleep .5; xcrun simctl openurl booted "http://127.0.0.1:$1/previews/try.html?auto=1$2"; wait; cat /tmp/sim-$1.txt; xcrun simctl io booted screenshot /tmp/sim-$1.png 2>/dev/null
