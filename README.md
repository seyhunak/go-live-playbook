# The go-live playbook

[![License: MIT](https://img.shields.io/github/license/seyhunak/go-live-playbook?color=0B5563)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/seyhunak/go-live-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/go-live-playbook/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/seyhunak/go-live-playbook?color=0B5563&logo=github)](https://github.com/seyhunak/go-live-playbook/forks)
[![Open issues](https://img.shields.io/github/issues/seyhunak/go-live-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/go-live-playbook/issues)
[![Last commit](https://img.shields.io/github/last-commit/seyhunak/go-live-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/go-live-playbook/commits/main)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-0B5563)](CONTRIBUTING.md)

[![Built with Claude Code](https://img.shields.io/badge/Built_with-Claude_Code-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)
[![Co-authored by Claude Opus 5.6](https://img.shields.io/badge/Co--authored_by-Claude_Opus_5.6-D97757?logo=anthropic&logoColor=white)](https://github.com/seyhunak/go-live-playbook/commits/main)

Four levels of freedom for an AI agent, and nine controls that decide when it moves up or down. Each control gets a diagram, pseudocode, evidence and the ways it fails. It comes as a 21-page PDF, a 20-slide deck you can edit and present, an 80-second GIF of the slides and a small program that decides from a log.

**[Read the playbook (PDF)](Go-live-playbook.pdf)** · **[Download the slide deck (PPTX)](https://github.com/seyhunak/go-live-playbook/raw/main/Go-live-playbook.pptx)** · **[Open the animated version (GIF)](Go-live-playbook.gif)** · **[Read the blog post](https://seyhunakyurek.com/blog/go-live-playbook)**

![Animated preview of all 20 slides, from the four levels through the nine controls, sample sizes, a worked example and a ten-week plan](Go-live-playbook.gif)

## The idea

An agent runs beside your team for 300 cases and makes two errors. That is 0.7%, and your limit is 1%. Is it ready? Not yet: on that evidence, the true error rate could still be about 2.1%.

Going live is not one decision. The agent earns more freedom one level at a time, for one type of case at a time, and it can lose that freedom again.

| Level | The agent | A person |
|---|---|---|
| **0. Shadow** | Works beside the team, and nobody uses its answers | Does all the work |
| **1. Assisted** | Prepares each case | Checks every one |
| **2. Tiered** | Finishes easy cases | Takes the rest, and samples the easy ones |
| **3. Sampled** | Acts within set limits | Checks a random sample |

If an action cannot be undone and a mistake would hurt somebody, the top level is Assisted, however good the results are.

## The nine controls

| | Answers | What it stops | How it usually fails |
|---|---|---|---|
| **1. Written pass mark** | Is it good enough? | Moving the goalposts | Set after the results |
| **2. Shadow run** | Is it good enough? | Surprises in live cases | Covers a quiet week |
| **3. Case types** | Is it good enough? | A flattering average | Rare types stay unknown |
| **4. Small first release** | How much can go wrong? | A bad day for everyone | Only easy cases |
| **5. Hard limits** | How much can go wrong? | An expensive hour | Raised, never lowered |
| **6. Random sample** | Would you notice? | Slow, silent decline | Swapped for odd cases |
| **7. Stop rule** | Would you notice? | Explaining it away | Nobody dares to use it |
| **8. Rollback** | Can you go back? | Being stuck with it | Nobody can do it by hand |
| **9. Change control** | Can you go back? | Borrowed trust | Skipped for small edits |

## Try the example

An invented shop has an agent that handles six types of case. Across all of them it made 11 errors in 1,690 random cases. That is 0.65%, under a 1% limit. How many types are ready to move up?

```bash
git clone https://github.com/seyhunak/go-live-playbook
cd go-live-playbook
python3 src/example/go_live.py
```

It runs offline and needs only Python 3.9 or later. Output:

```text
All types and versions together: 11 errors in 1,690 random cases = 0.65%

Order status      PROMOTE    Assisted -> Tiered   0 of 320
   the error rate is probably no higher than 0.93%, within the 1% limit
Address change    HOLD       stays Assisted       2 of 300
   it could still be 2.1%: 328 more clean cases needed
Invoice copy      ROLL BACK  Tiered -> Assisted   0 of 60
   new version with only 60 random cases: 239 more clean cases needed
Small refund      ROLL BACK  Tiered -> Assisted   9 of 200
   the error rate is at least 2.4%, above the 2% limit
Cancellation      ROLL BACK  Assisted -> Shadow   0 of 160
   1 serious error: find the cause first
Large refund      HOLD       stays Assisted       0 of 310
   it meets the limit, and this is the top level you allow
```

To see how many cases you need, run `python3 src/example/go_live.py --sizes`:

```text
Random cases needed to show, with 95% confidence, that the error rate is below a limit

Limit    0 errors    1 error   2 errors   3 errors
5.0%           59         93        124        153
2.0%          149        236        313        386
1.0%          299        473        628        773
0.5%          598        947      1,258      1,549
```

To decide for your own agent, save one row for each checked case and one rule for each type:

```text
id,type,version,picked,result
c0001,Order status,v2,random,ok
c0002,Small refund,v2,flagged,error
```

```json
{"version": "v2", "types": {"Order status": {"level": 1, "top": 3, "limit": 0.01}, "Small refund": {"level": 2, "top": 3, "limit": 0.02}}}
```

```bash
python3 src/example/go_live.py --log my-log.csv --rules my-rules.json
```

`picked` is `random` or `flagged`, and `result` is `ok`, `error` or `serious`. Only random cases count towards the error rate. A serious error counts wherever it was found. Cases from an older version do not count. Start a new log after each move, so that the next level is judged on new cases.

**The shop and its cases are invented.** The program trusts the labels in the log, treats every case as independent and does not correct for looking many times. Use its answer as advice for the person who decides. Remove personal data from a log before you share it.

## What's inside

| Topic | PDF page | Slide |
|---|---|---|
| Five rules | 2 | – |
| The four levels | 3 | 2 |
| Find your control | 4 | 3–4 |
| The nine controls | 5–13 | 5–13 |
| Side-by-side comparison | 14 | 14 |
| Moving up and down | 15 | 15 |
| One agent, several levels | 16 | – |
| How many cases are enough | 17 | 16 |
| Decide from a log | 18 | 17 |
| Ten weeks, three decisions | 19 | 18 |
| Printable checklist | 20 | – |
| Sources | 21 | 20 |

The deck has speaker notes on every slide. Its tables and diagrams are native objects, and its colors come from the theme, so you can rebrand it in PowerPoint.

## Sources

| Source | Used for |
|---|---|
| [Kaplan and Irvin, 2015](https://doi.org/10.1371/journal.pone.0132382) | Declaring the goal in advance |
| [Wong and others, 2021](https://doi.org/10.1001/jamainternmed.2021.2626) | Testing on your own cases |
| [Buolamwini and Gebru, 2018](https://proceedings.mlr.press/v81/buolamwini18a.html) | Averages that hide a bad group |
| [Kohavi and others, 2009](https://ai.stanford.edu/~ronnyk/ExPThinkWeek2009Public.pdf) | How often good ideas fail a test |
| [US SEC, press release 2013-222](https://www.sec.gov/news/press-release/2013-222) | Software without hard limits |
| [Budzyń and others, 2025](https://doi.org/10.1016/S2468-1253(25)00133-5) | Skills that may fade |
| [Chen and others, 2023](https://arxiv.org/abs/2307.09009) | Behavior that changes between versions |
| [Beyer and others, 2016](https://sre.google/sre-book/introduction/) | Outages caused by changes |

**None of these sources tested how to launch an AI agent.** They come from medicine, software, trading and face analysis, and they measure different things, so do not compare numbers across pages. For each one, the abstract or the passage with the quoted figures was checked, not every page. The regulator's press release was read through a search summary.

The levels, controls, plan and checklists are this playbook's recommendations, not findings from these sources. The sample sizes are standard statistics. The costs on PDF page 9 and the error rates on page 10 are calculated from invented numbers. The pseudocode is illustrative and has not been run. The example has been run and tested. None of this is legal advice.

### Not affiliated

This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named here. Names and trademarks belong to their owners.

## Build it yourself

You need Node.js 18 or later and Python 3.9 or later. The PDF build downloads fonts from Google Fonts, so it needs a network connection.

```bash
npm install
npx playwright install chromium
npm test
npm run build
```

`npm run build` makes the PDF and the deck. To make one, use `npm run pdf` or `npm run deck`.

The GIF is made separately from the finished deck. It needs [Poppler](https://poppler.freedesktop.org/) and [ffmpeg](https://ffmpeg.org/). Export the deck to PDF from Keynote, PowerPoint or another app, then run:

```bash
npm run gif -- slides.pdf
```

On a Mac, `npm run gif` without a file tries to export through Keynote for you.

Edit the sources, not the finished files:

```text
src/content/controls.json  The nine controls, shared by the PDF and the deck
src/playbook/build.py      The other PDF pages, diagrams and styles
src/deck/build.js          The other slides, charts and speaker notes
src/deck/gif.js            GIF export from the finished deck
src/example/               The worked example, its data and its tests
```

## Contributing

Corrections, better evidence and lessons from real systems are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

See also the companion playbooks on [human in the loop](https://github.com/seyhunak/human-in-the-loop-playbook), [AI evals](https://github.com/seyhunak/ai-evals-playbook), [RAG architectures](https://github.com/seyhunak/rag-architectures-playbook), [agent security](https://github.com/seyhunak/agent-security-playbook), [AI cost](https://github.com/seyhunak/ai-cost-playbook), [MCP implementation](https://github.com/seyhunak/mcp-implementation-playbook) and [AI-native software delivery](https://github.com/seyhunak/ai-native-sdlc-playbook).

## License

[MIT](LICENSE). You can use, adapt and share the playbook and its source, including commercially, if you keep the copyright notice. Cited figures belong to their publishers.
