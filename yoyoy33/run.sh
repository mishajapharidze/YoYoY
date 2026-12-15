#!/bin/bash
set -eu
cd "$(dirname "$0")"
umask 077
for py in /usr/bin/python3 /usr/local/bin/python3 /usr/bin/python python3; do
 if "$py" -c 'import sys;sys.exit(sys.version_info<(3,9))' 2>/dev/null; then
   echo "Python OK: $py"
   exec "$py" -B update.py --publish
 fi
done
echo 'FAIL: Python 3.9+ required'
exit 1
