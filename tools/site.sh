#!/bin/sh
# makes the 1.0 pages in docs/ from tools/site/*.body: tools/site.sh IMAGE.xz RAWSIZE URL DATE
cd "$(dirname "$0")/.." || exit 1
f=${1:-chamesle-1.0-amd64.img.xz}
size=unknown; [ -f "$f" ] && size=$(($(wc -c <"$f") / 1000000))" MB"
cp tools/site/style docs/plain.css
page() {
	{
		printf '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width">\n<title>%s</title>\n<link rel="stylesheet" href="plain.css">\n<link rel="icon" href="img/c.svg">\n</head>\n<body>\n' "$3"
		printf '<h1><a href="./"><img id="logo" src="img/c.svg" width="64" height="58" alt=""></a> %s</h1>\n<p>' "$2"
		printf '<a href="./">Home</a> | <a href="download.html">Download</a> | <a href="install.html">Install</a> | <a href="mag.html">Packages</a> | <a href="desktop.html">A desktop</a> | <a href="noel.html">Noel</a> | <a href="source.html">Source</a> | <a href="https://ko-fi.com/L6N725GI1V">Ko-fi</a></p>\n<hr>\n'
		sed "s|@FILE@|${f##*/}|g; s|@SIZE@|$size|; s|@RAW@|${2:+$raw}|; s|@URL@|$url|; s|@DATE@|$date|" "tools/site/$1.body"
		printf '</body>\n</html>\n'
	} >"docs/$1.html"
}
raw=${2:-unknown}; url=${3:-#}; date=${4:-$(date +%F)}
page index Chamesle "Chamesle"
page download "Download Chamesle 1.0" "Download - Chamesle"
page install "Installing Chamesle" "Install - Chamesle"
page mag "Packages and services" "Packages - Chamesle"
page desktop "A desktop" "A desktop - Chamesle"
page noel "Noel" "Noel - Chamesle"
page source "Source" "Source - Chamesle"
