# Read-only publication ledger. Run on the original main checkout after push.
set -eu
repo=DaronPopov/tcfp-2026-revision
test "$(git remote get-url origin)" = "https://github.com/$repo.git"
test "$(gh repo view "$repo" --json visibility --jq .visibility)" = PRIVATE
head=$(git rev-parse HEAD)
remote=$(git ls-remote --exit-code origin refs/heads/main | cut -f1)
test "$(git rev-parse HEAD^)" = 02afddf6a2500c557f26adb04ce35526da74c457
test -f manifests/R02.sha256
test "$head" = "$remote"
echo "Private synchronization PASS $remote"
test -z "$(git status --porcelain)"
sha256sum --quiet -c manifests/R02.sha256
echo "Final local and remote verification PASS $head"
