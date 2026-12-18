# SungChan Kim — personal academic homepage

Static site served by GitHub Pages: https://sebastian-0918.github.io/

`index.html` (English) and `ko/index.html` (Korean) are generated from one file,
`_build/data.json`. Do not edit the two HTML files by hand; they are overwritten.

## How to update

**On github.com (no tools needed)**

1. Open `_build/data.json` and click the pencil icon.
2. Edit, also change `"updated"` near the top to today's date, then **Commit changes**.
3. The "Build site" action rebuilds both pages; the site changes in a minute or two.
   If the JSON is broken (a missing comma or quote), the action fails, GitHub sends
   an e-mail, and the site stays as it was. See the Actions tab for the error line.

**On the PC**

```
git pull
(edit _build/data.json)
python -X utf8 _build/build.py     # optional: preview locally
git add -A && git commit -m "update" && git push
```

Always `git pull` first, because edits made on github.com are not on the PC yet.
