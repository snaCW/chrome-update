#!/bin/bash

path="/usr/local/bin/chrome-update"
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

content="#!/bin/bash
python \"$script_dir/main.py\" \"\$@\"
"

echo "$content" | sudo tee "$path" > /dev/null
sudo chmod 755 "$path"

echo "Installed."