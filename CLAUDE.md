# moundfinder

A test of whether a program can find known archaeological mounds in LiDAR, anywhere in the world, and how dense the data has to be. Start every session by reading this file and [`docs/STATUS.md`](docs/STATUS.md).

| Where | What |
| --- | --- |
| `docs/STATUS.md` | Current phase, results, what is left and what the owner must decide |
| `docs/flight-plan.md` | The flight over Tamtoc, on paper, with the permits first |
| `docs/tamtoc.md` | The first site, and why it could not be tested |
| `docs/decisions.md` | What was chosen, and why |
| `docs/sources.md` | Every source, with its link, date, resolution and terms |
| `docs/agent-log.md` | What went wrong, and the rule that it left |

## Rules

- **Coordinates of possible sites never leave this computer.** They go in `privado/`. No map, report, screenshot, commit or video shows them or lets anyone work them out. Sites open to the public, and those in an official open list, can be named.
- **Nothing here leads to digging, collecting or entering land.** What looks like an unregistered site is reported to the heritage authority of that country, such as INAH in Mexico.
- **A mound on a map is a "candidate".** Never "pyramid found".
- **Do not look for new sites.** The scope is the whole world, but only known mounds. Anything else is decided later, with the numbers of this test.
- **Everything runs locally, in Python, with open tools.** No keys and no paid services.
- **Ask first** before installing something, downloading more than 500 MB, or uploading anything.
- **No data of 15 m or more.** It is not enough.
- **No drone flies because of this project before its permits exist.** This repository only plans.
- **Read the rules of each country** before using its data or naming its sites.
- **Stop at the end of phases 1 and 2,** so the owner can look. "The data is not enough" is a valid result.
- Every piece of data goes in `docs/sources.md` with its source, link, date, resolution and terms.
- One commit per phase, with `docs/STATUS.md` up to date. Conventional Commits, with no co-author line.
- English in code, docs and commits. The report in `reporte/index.html` is in Spanish, for the owner.
- Say what was measured, what was only read, and what could not be checked.
- A check is not trusted until it has been seen failing.
