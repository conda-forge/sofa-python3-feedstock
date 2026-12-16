#!/bin/bash
# No binary may bind a Python symbol to libpython: conda's python executable has its own
# copy of the runtime, and the one of libpython is not initialized (segfault on import).
set -e
PLUGIN="$CONDA_PREFIX/lib/libSofaPython3.dylib"
SITE=$(python -c 'import sysconfig; print(sysconfig.get_path("platlib"))')
status=0
count=0
while IFS= read -r f; do
    count=$((count + 1))
    if nm -m "$f" | grep -E '\(from (libpython|Python)'; then
        echo "ERROR: $f binds the symbols above to libpython"
        status=1
    fi
done < <(echo "$PLUGIN"; find "$SITE"/Sofa* -name '*.so')
[ "$count" -gt 1 ] || { echo "ERROR: no binding module found in $SITE"; status=1; }
# ... but the plugin has to load libpython, for runSofa.
otool -L "$PLUGIN" | grep 'libpython' || { echo "ERROR: $PLUGIN does not load libpython"; status=1; }
exit $status
