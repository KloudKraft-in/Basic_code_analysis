Day 3 starter pack - Middleware Flow, Troubleshooting & Developer Escalation
Deploy to /labfiles/src-day3 (read-only). Learners copy it:  cp -r /labfiles/src-day3 ~/src-day3

lab1-middleware/   orders-api (Express 4.21, port 3000) and catalog-api (NestJS 10.4, port 3100)
lab2-runtime/      node/ (scenarios r1-r3, fixes/), java/ (billing-service, dev/prod settings), dotnet/ (Retail.Loyalty + logs R7/R8)
lab3-ownership/    retail-platform.bundle (monorepo: 4 services, 2 shared libraries, config) + incident INC-3051 logs
lab4-escalation/   escalation template, bad/good examples, review rubric, scenario INC-3062
lab5-workshop/     incident pack INC-3107 (3 pod logs, metrics, alerts, deploy events, support tickets)
tools/             tracewalk.py (Java/.NET/Node.js), logcorr.py, owner.py, escalation_check.py

VM requirements: Node.js 18+ (22 recommended) with npm; JDK 17+; Python 3.10+; Git 2.34+; curl; nano or vi.
Lab 1 needs npm packages: run "npm install" in lab1-middleware/orders-api and catalog-api while online,
or provide /labfiles/src-day3-node_modules/{orders-api,catalog-api}/node_modules for offline VMs.
Ports 3000 and 3100 free.
