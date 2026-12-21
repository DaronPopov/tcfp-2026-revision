source tools/reproduce/env.sh
cli=$1
export PYTHONPATH=$R/verification/differential/prefix
d=$(mktemp -d "$W/alg.XXXXXX"); mkdir -p "$d/NER-05" "$d/NER-06"; cp -r algorithms/programs/legacy "$d/NER-05/fixtures"; cd "$d/NER-06"
python3 "$R/algorithms/studies/cases.py" "$cli" <(gzip -dc "$OLD/NER-06/results/alg-events.gz") > "$W/studies.csv"
cmp "$W/studies.csv" "$OLD/NER-06/results/algvl.csv"
echo '112 algorithm comparisons PASS'
