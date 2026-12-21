set -euo pipefail
umask 077
test -f R01.md
find . -type f ! -path './manifests/R01.sha256' -print0 | LC_ALL=C sort -z | xargs -0 sha256sum >manifests/R01.sha256
sha256sum --quiet -c manifests/R01.sha256
