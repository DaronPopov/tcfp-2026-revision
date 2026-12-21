set -euo pipefail
d=$HOME/.cache/tcfp-r01
mkdir -p "$d/tex"; cd "$d"
for p in texlive-latex-base texlive-latex-recommended texlive-pictures texlive-luatex;do
 meta=$(apt-cache show "$p")
 url=$(awk '/^Filename:/{print $2; exit}' <<< "$meta")
 hash=$(awk '/^SHA256:/{print $2; exit}' <<< "$meta")
 echo "$p $url $hash"
 if ! test -f "$p.deb";then
   curl -fsSL --retry 1 "https://archive.ubuntu.com/ubuntu/$url" -o "$p.deb"
 fi
 echo "$hash  $p.deb"|sha256sum -c -
 dpkg-deb -x "$p.deb" tex
done
uv venv --python /usr/bin/python3 "$d/venv"
uv pip install --python "$d/venv/bin/python" pymupdf pillow
