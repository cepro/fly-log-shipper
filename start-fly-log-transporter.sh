#!/bin/bash
set -euo pipefail

template() { eval $'cat <<_EOF\n'"$(awk '1;END{print"_EOF"}')"; }
sponge() { cat <<<"$(cat)" >"$1"; }
filter() { for i in "$@"; do template <"$i" | sponge "$i" || rm "$i"; done; }
filter /etc/vector/sinks/*.toml 2>&-
echo 'Configured sinks:'
find /etc/vector/sinks -type f -name '*.toml' -exec basename -s '.toml' {} \;

# Vector 0.57+ only fills in ${VAR} in config files when asked. vector.toml
# needs it for the NATS address, queue, subject, org and ACCESS_TOKEN. All of
# these come from fly.toml and Fly secrets, which we control.
exec vector --dangerously-allow-env-var-interpolation -c /etc/vector/vector.toml -C /etc/vector/transforms -C /etc/vector/sinks
