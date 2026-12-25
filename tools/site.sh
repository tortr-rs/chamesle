#!/bin/sh
# makes every page in docs/ from tools/site/NAME.body: tools/site.sh IMAGE.xz RAWSIZE URL DATE
# a body starts with <!-- nav|title|description -->; what comes after </main> in it stays after it
cd "$(dirname "$0")/.." || exit 1
s=tools/site
f=${1:-chamesle-1-amd64.img.xz}; raw=${2:-unknown}; url=${3:-#}; date=${4:-$(date +%F)}
size="about 280 MB"; [ -f "$f" ] && size=$(($(wc -c <"$f") / 1000000))" MB"
cp $s/style.css docs/style.css

guides="handbook-install handbook-userland handbook-system handbook-troubleshooting"
chapters="handbook-about handbook-preparing handbook-installing handbook-mag handbook-rifle handbook-base handbook-kernel handbook-iso handbook-maintaining handbook-desktop handbook-files"

title() { sed -n '1s/^<!-- [^|]*|\([^|]*\)|.*/\1/p' $s/$1.body; }
nav() {
	n=
	for l in "Home|./" "Download|download.html" "Handbook|handbook.html" "Packages|packages.html" "News|new.html" \
	    "Board|board.html" "Chat|chat.html" "Source|source.html" "About|about.html"; do
		[ -n "$n" ] && printf ' |\n'
		if [ "${l%%|*}" = "$1" ]; then printf '<b>%s</b>' "${l%%|*}"; else printf '<a href="%s">%s</a>' "${l#*|}" "${l%%|*}"; fi
		n=1
	done
	echo
}
# before and after, in a chapter or a guide
around() {
	for g in "$chapters" "$guides"; do
		case " $g " in *" $1 "*) ;; *) continue;; esac
		p= a= seen=
		for c in $g; do
			if [ "$c" = "$1" ]; then seen=1; elif [ -z "$seen" ]; then p=$c; elif [ -z "$a" ]; then a=$c; fi
		done
		printf '<p class="pn">'
		[ -n "$p" ] && printf '<a href="%s.html">&larr; %s</a> | ' $p "$(title $p)"
		printf '<a href="docs.html">Contents</a>'
		[ -n "$a" ] && printf ' | <a href="%s.html">%s &rarr;</a>' $a "$(title $a)"
		printf '</p>\n'
	done
}
contents() {
	for c in $chapters; do
		sed -n 's|^<h2>\([0-9]*\)\. \(.*\)</h2>|<h3><a href="'$c'.html">\1. \2</a></h3>|p' $s/$c.body
		echo '<ul>'
		sed -n 's|^<h3 id="\([^"]*\)">\(.*\)</h3>|<li><a href="'$c'.html#\1">\2</a></li>|p' $s/$c.body
		echo '</ul>'
	done
}
fill() { sed "s|@FILE@|${f##*/}|g; s|@SIZE@|$size|g; s|@RAW@|$raw|g; s|@URL@|$url|g; s|@DATE@|$date|g"; }
for b in $s/*.body; do
	n=${b##*/}; n=${n%.body}
	IFS='|' read -r sec t d <<H
$(sed -n '1s/^<!-- \(.*\) -->$/\1/p' $b)
H
	[ "$t" = Chamesle ] && full="Chamesle, an operating system" || full="$t - Chamesle"
	[ $n = index ] && u= || u=$n.html
	{
		cat <<H
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$full</title>
<meta name="description" content="$d">
<link rel="canonical" href="https://chamesle.org/$u">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Chamesle">
<meta property="og:title" content="$full">
<meta property="og:description" content="$d">
<meta property="og:url" content="https://chamesle.org/$u">
<link rel="stylesheet" href="style.css?104">
<link rel="icon" href="img/c.svg?3">
</head>
<body>

<div id="page">

<div id="top">
<h1><a href="./"><img src="img/c-white.svg?3" alt="" width="49" height="54"><span>Chamesle</span></a></h1>
</div>

<div id="nav">
H
		nav "$sec"
		printf '</div>\n\n<main>\n'
		around $n
		sed '1d; /^<!-- end -->$/,$d' $b | fill
		[ $n = docs ] && contents
		around $n
		cat <<H
</main>

<hr>
<div id="foot">
Something wrong on this page? Tell us on the <a href="board.html">board</a>.<br>
Chamesle installs with <code>chamesle-install</code>, or by hand from the <a href="handbook.html">handbook</a>.<br>
Supported by Lech Poznań (Lewandowski is the GOAT. This message is not endorsed by the Ekstraklasa.)<br>
<a href="#" id="edit-link">Edit text</a><br>
Chamesle 1, $date
</div>

</div>

H
		sed -n '/^<!-- end -->$/,$p' $b | sed 1d
		printf '<script src="edit.js"></script>\n</body>\n</html>\n'
	} >docs/$n.html
done
{
	printf '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
	for b in $s/*.body; do
		n=${b##*/}; n=${n%.body}
		case $n in 404|post|submit) continue;; index) n=;; *) n=$n.html;; esac
		printf '  <url><loc>https://chamesle.org/%s</loc></url>\n' "$n"
	done
	echo '</urlset>'
} >docs/sitemap.xml
