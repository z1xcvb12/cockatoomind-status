# CockatooMind status

Public status page for https://cockatoomind.com — https://status.cockatoomind.com/ (old URL https://z1xcvb12.github.io/cockatoomind-status/ redirects)

A GitHub Actions job (`.github/workflows/probe.yml`) checks `/wp-json/sydtech/v1/status` every 10 minutes from outside the home network and force-pushes `status.json` + `history.json` (30 days) to the `data` branch; `index.html` (GitHub Pages, main) reads them. Only public fields are published (up/down, HTTP code, response time, DB/jobs ok, version).
