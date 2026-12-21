set -eu
source ../NER-05/env.sh
d=$(cat results/project)
cp TCFPFormal/Execute.lean results/lean.in "$d"
(cd "$d"; /usr/bin/time -v lake env lean Execute.lean)
cmp "$d/lean.out" results/words
sha256sum "$d/lean.out" results/words
