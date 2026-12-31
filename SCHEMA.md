# Mindful Scroll lesson format

This repo holds the study courses for the Mindful Scroll app, one file per course:

| Course | File | Opened from | Lesson/unit ids |
|---|---|---|---|
| Physics | `physics.json` | Study → Physics | anything unique (existing ones have no prefix) |
| Calculus | `calc.json` | Study → Calc | **must start with `calc-`**, e.g. `calc-u6-riemann-sums` |
| AI | `ai.json` | Tech tab | **must start with `ai-`**, e.g. `ai-neuron-weights` |

The app downloads a course file (and every image it uses) each time that course is
opened, so anything pushed here shows up on the phone without reinstalling. All files
use the same format, described below.

Give this file to whoever (or whatever agent) writes lessons. It is the whole contract.

## Rules that matter most

1. **Never change or reuse an `id` that already exists**, in any course file.
   Progress is saved by lesson `id`. Renaming one makes that lesson look unfinished;
   reusing one marks a new lesson as already done. Titles can change freely.
2. **Add new chapters as new units at the end** of `units` (and new lessons at the end
   of a unit). Lessons unlock in order, so inserting one in the middle locks
   everything after it until it's done.
3. **Never change an image file in place.** The phone saves images by file name. To fix
   a picture, upload it under a new name (e.g. `fig2b.png`) and point the step at that.
4. **Run the validator before every push:**
   `python3 validate.py <file> --previous <copy of the file before your edit>`.
   It must say `0 errors`. If a broken file gets pushed anyway, the app ignores it and
   keeps the last good version: nothing breaks, but the new chapter won't appear.
5. Keep `format` at `1`. The repo is **public**: don't upload anything with names,
   grades or other personal info.

## From packet to unit (workflow)

When given a new packet or chapter (photos or PDF):

1. Make **one unit per packet/chapter**: `id` like `ch4-momentum` or `calc-u6`,
   `title` from the chapter, `subtitle` with the main topics. For Calculus, set
   `number` to the class's unit number.
2. Split it into **lessons of one idea each**, following the packet's order. Each
   lesson teaches with `read` steps and checks with questions. Length can vary
   (a short idea might be 4 steps, a dense one 15+), but long text is hard to read on a
   phone, so prefer more lessons over very long ones.
3. Turn the packet's own questions into steps, keeping their wording and numbers
   where possible:
   - one correct option → `choice`; "select all" → `multi`
   - calculation with one number → `number`
   - a word or short phrase → `blank`
   - multi-step problems, explanations, derivations, drawing → `free` with a full worked `solution`
4. **Figures:** crop each diagram or graph the questions need from the packet (just
   the figure, not the whole page), save it as PNG or JPG under
   `images/<unit-id>/`, e.g. `images/ch4-momentum/fig3.png`, under ~1.5 MB, and
   reference it with `image` plus a short `alt`. Redrawing a simple diagram is fine
   too.
5. Add a **Khan Academy link** for the unit in `resources` (see "Resources").
6. **Start every unit with a diagnostic** (`"kind": "diagnostic"`, first in `lessons`):
   6–12 questions, at least one per skill in the unit, new ones (not copies of lesson
   questions). It's always open, sits above the path, and ends with a per-skill breakdown.
7. End every unit with a **chapter quiz** (`"kind": "quiz"`): 8–20 mixed questions
   covering the whole chapter, packet-style, no `read` steps.
8. Give every question a **`skill`** and the harder ones a **`hint`** (see "Skills and hints").
9. Add the unit's must-know formulas, rules and definitions to **`fundamentals`** (see below).
10. Update `updated` to today's date, run the validator, then push the course file and
   the new images together.

## Shape

```json
{
  "format": 1,
  "id": "calc",
  "title": "Calculus",
  "updated": "2026-11-17",
  "resources": [ { "title": "Khan Academy · AP Calculus AB", "url": "https://www.khanacademy.org/math/ap-calculus-ab" } ],
  "units": [
    {
      "id": "calc-u6",
      "number": 6,
      "title": "Integration",
      "subtitle": "Riemann sums, definite integrals, FTC",
      "color": "teal",
      "resources": [ { "title": "Khan Academy · Unit 6", "url": "https://www.khanacademy.org/search?page_search_query=riemann%20sums" } ],
      "lessons": [
        { "id": "calc-u6-riemann", "title": "Riemann sums", "symbol": "chart.bar", "steps": [ ... ] },
        { "id": "calc-u6-quiz", "title": "Unit 6 quiz", "kind": "quiz", "steps": [ ... ] }
      ]
    }
  ]
}
```

| Field | Required | Notes |
|---|---|---|
| `id` (top level) | yes | `physics`, `calc` or `ai`. Never change it. |
| `units[].id`, `lessons[].id` | yes | Lowercase words joined by `-`, unique across **all** course files. In `calc.json` they must start with `calc-`, in `ai.json` with `ai-`. Never change after publishing. |
| `units[].number` | no | The number shown as "Unit N". Use the class's unit number (Calculus started at Unit 5). Defaults to the unit's position in the file. |
| `units[].resources` | no | Extra practice links shown under the unit, e.g. the matching Khan Academy unit. See "Resources". |
| `resources` (top level) | no | Links for the whole course, shown at the bottom. If missing, the app shows Khan Academy's course page. |
| `units[].color` | no | `blue`, `green`, `orange`, `purple`, `teal` or `pink`. Default `blue`. Vary it between units. |
| `lessons[].kind` | no | `lesson` (default), `quiz`, `diagnostic` or `project` (see "Projects"). In a lesson, missed questions repeat at the end. A quiz doesn't repeat them; it ends with a score and a review of the misses. A diagnostic works like a quiz but is always open (not on the unlock path) and ends with a score per skill plus which lesson to study. |
| `lessons[].symbol` | no | An [SF Symbol](https://developer.apple.com/sf-symbols/) name, e.g. `atom`, `bolt`, `scalemass`, `waveform`, `function`, `chart.xyaxis.line`, `chart.bar`, `sum`, `lightbulb`, `arrow.right`. Wrong names show nothing, so stick to common ones. Quizzes default to a checkered flag. |
| `lessons[].pass` | no | Quizzes only. Percent needed to pass, e.g. `70`. Below it the quiz isn't marked done, so the path stays locked until a retake passes. |
| `lessons[].xp` | no | Default 10 (quiz 20, project 50). Replays earn half. |

## Fundamentals (spaced repetition)

```json
"fundamentals": [
  { "id": "calc-f-chain-rule", "type": "choice", "skill": "Derivative rules",
    "prompt": "d/dx [f(g(x))] = ?", "choices": ["f′(g(x))·g′(x)", "f′(x)·g′(x)", "f′(g′(x))"], "correct": 0,
    "explain": "Outside derivative × inside derivative." }
]
```

A top-level list of short **drill cards** for things that must be automatic: formulas,
derivative rules, definitions, units, constants. They show in the course's
**Fundamentals** section, where the learner "reps" them. A missed card comes back the same
day; each correct answer pushes it further out (1, 2, 4, 8, 16, 32 days). A card is
**locked in** once it has been remembered over about two weeks.

- Same step types as questions (`choice`, `multi`, `truefalse`, `number`, `blank`).
  **Not `read`, `video` or `task`.** Avoid `free`, which is slow to rep.
- **Every card needs a unique, permanent `id`** (`calc-f-…` in Calculus, e.g.
  `phys-f-…` in Physics). Its schedule is saved by id, so never rename or reuse one.
- One fact per card, answerable in a few seconds. Give each a `skill` and an `explain`.
- Mix up which position the right choice is in (the app doesn't shuffle choices).
- Add new cards to the end of the list as each unit introduces new formulas or rules.

## Skills and hints

```json
{ "type": "number", "skill": "Mean Value Theorem",
  "prompt": "f(x) = x² on [1, 3]. Find c from the MVT.", "value": 2,
  "hint": "Set f′(c) equal to the average rate of change." }
```

- **`skill`** (any question): what it practices. The app tracks your first-try
  results per skill, shows your weakest ones as **Focus areas** with a one-tap practice
  set, and lists everything under **All skills**.
  - Use **the title of the lesson that teaches the skill** as the skill name, spelled
    exactly the same, so the app can point you to that lesson. (Questions in a regular
    lesson without a `skill` count toward that lesson's title.)
  - Questions in quizzes and diagnostics **must** have a `skill`.
  - A skill that isn't taught by one lesson (like "Optimization") is fine. Just reuse
    the same spelling everywhere.
- **`hint`** (any question): a nudge shown when the learner taps **Hint**. It must not
  give the answer (the validator warns if it seems to). Point to the first step instead,
  e.g. "Factor f′(x) first." Using a hint counts as half credit for skill tracking.

## Resources (Khan Academy links)

```json
"resources": [
  { "title": "Khan Academy · Unit 5", "subtitle": "Analytical applications of differentiation",
    "url": "https://www.khanacademy.org/math/ap-calculus-ab/ab-diff-analytical-applications-new" }
]
```

Give every new unit a link to the matching Khan Academy unit. They open in Safari.
**Only use a Khan URL you're sure exists.** If you're not sure, use a search link instead,
which always works:
`https://www.khanacademy.org/search?page_search_query=mean%20value%20theorem`

## Text formatting

`text`, `prompt`, `explain`, `solution` and `choices` support `**bold**`, `*italic*` and
line breaks (`\n`; `\n\n` for a new paragraph). Write math in plain text with Unicode:
`v² = u² + 2as`, `Δp = F·Δt`, `f′(x)`, `f″(x)`, `√x`, `∫₀² x² dx`, `lim x→0`, `θ`, `π`, `≤`, `∞`.
LaTeX is **not** rendered. For a formula that can't be written that way, use an image.

## Pictures

Any step can have:

```json
"image": "images/ch4-momentum/fig3.png",
"alt": "Two carts on a track, 2 kg moving right at 3 m/s toward a 1 kg cart at rest"
```

The path is relative to the course file in this repo (a full `https://` link also
works). Pictures show on a white card, and you can tap one to zoom. `choice` and `multi`
can also have one picture per option, shown in a 2-column grid. This is good for
"which graph shows…":

```json
"choices": ["A", "B", "C", "D"],
"choiceImages": ["images/calc-u5/graph-a.png", "images/calc-u5/graph-b.png", "images/calc-u5/graph-c.png", "images/calc-u5/graph-d.png"]
```

## Videos, code and read-aloud

These fields work on **any** step, questions included:

| Field | What it does |
|---|---|
| `video` | A YouTube link, or an `https://` link ending in `.mp4`, `.m4v`, `.mov` or `.m3u8`. Plays inside the app and needs internet. |
| `videoTitle`, `videoStart` | The video's name, and the second to start from. |
| `code` | Shown in a code block with Copy and Share buttons. Use `\n` for new lines and spaces for indents. Keep lines under ~50 characters. |
| `link` | `{ "title": "Open Google Colab", "url": "https://…" }`, shown as a button. |
| `say` | What the read-aloud button should say **instead of** the text on screen. |

- **Only use a video you've checked:** open the link, make sure it's the right one and that
  its owner allows playing it on other sites. Prefer short, clear ones, and never make a
  question depend on a video, since it can disappear or be blocked offline.
- **Read-aloud** already works on every step without doing anything. It reads the title, text,
  question and choices, says symbols like × and √ in words, and skips code. Add `say` only
  when the text would sound wrong out loud, like a long formula. In a question, `say` must
  not give away the answer.

## Projects (hands-on builds)

A lesson with `"kind": "project"` is a checklist, not a quiz. Ticks are saved, so it can take
several days. It's done when every task is ticked.

```json
{ "id": "ai-neuron-build", "title": "Build: a neuron that learns", "kind": "project",
  "goal": "Write a neuron in Python and watch it teach itself.",
  "needs": ["A computer", "A Google account (free)"], "minutes": 40,
  "steps": [
    { "type": "read", "title": "What you'll use", "text": "Google Colab runs Python in the browser." },
    { "type": "task", "id": "hello", "title": "Run your first line", "text": "Paste this and press play.",
      "code": "print(\"Hello\")", "check": "Hello appears under the cell.",
      "link": { "title": "Open Google Colab", "url": "https://colab.research.google.com" } }
  ] }
```

- Only `read`, `video` and `task` steps show in a project.
- Every `task` needs an `id` that is unique in its project. **Never change it**: the tick is saved by it.
- `check` says what they should see if it worked. Give every task one.
- **Run all code yourself, in order, before publishing it.** Broken code stops a beginner completely.
- Only use free tools, and don't ask for passwords, payments or photos of people.

## The AI course (`ai.json`)

Each **unit** is one short course in the Tech tab. The learner starts with **zero knowledge**
of AI and of coding.

- Order inside a unit: 5 to 8 lessons, then an **exam** (`quiz` with `"pass": 70`, about 10
  questions), then a **project** that uses what the unit taught. No diagnostic is needed.
- One idea per lesson. Explain every new word the first time, in **bold**, with an everyday
  example. Only use words that were taught earlier.
- Two or three short sentences per `read` step, then a question about it.
- Add new units at the end, ids like `ai-robots` and `ai-robots-sensors`, cards like `ai-f-…`.

## Step types

### `read`: teach an idea
```json
{ "type": "read", "title": "Impulse", "text": "Impulse is force × time…", "image": "images/ch4/impulse.png", "alt": "…" }
```
Needs `text`, `image`, `video` or `code`.

### `choice`: one correct option
```json
{ "type": "choice", "prompt": "A runner covers 100 m in 20 s. Average speed?",
  "choices": ["2 m/s", "5 m/s", "20 m/s"], "correct": 1,
  "explain": "100 m ÷ 20 s = 5 m/s." }
```
`correct` is the **position starting at 0** (here `1` = "5 m/s").

### `multi`: select all that apply
```json
{ "type": "multi", "prompt": "Which are vector quantities?",
  "choices": ["Speed", "Velocity", "Mass", "Force"], "answers": [1, 3],
  "explain": "Velocity and force have direction." }
```
`answers` lists **every** correct position. All of them, and only them, must be picked.

### `truefalse`
```json
{ "type": "truefalse", "prompt": "A parked car has kinetic energy.", "isTrue": false,
  "explain": "v = 0, so KE = 0." }
```

### `number`: type a number
```json
{ "type": "number", "prompt": "What net force accelerates a 2 kg ball at 5 m/s²?",
  "value": 10, "tolerance": 0.01, "unit": "N", "explain": "F = 2 × 5 = 10 N." }
```
Correct if within `tolerance` of `value` (default 0.001). Give rounding room for
decimals (e.g. `0.05`, or about 1% of the answer), and say in the prompt which `g`
to use. `unit` is optional and shown next to the box. The learner doesn't type it.

### `blank`: fill in a word or phrase
```json
{ "type": "blank", "prompt": "An object's resistance to changes in motion is called ___.",
  "accept": ["inertia"], "explain": "Newton's first law is also called the law of inertia." }
```
Case, extra spaces and a final period are ignored. List spelling variants and
synonyms in `accept`; the first one is shown as the answer. If an answer is a number,
it's also compared as a number (using `tolerance`).

### `free`: show-your-work / free response (self-graded)
```json
{ "type": "free",
  "prompt": "A 0.15 kg ball hits a wall at 20 m/s and bounces back at 15 m/s. Find the impulse on the ball.",
  "image": "images/ch4/ball-wall.png", "alt": "Ball bouncing off a wall",
  "solution": "Take toward the wall as +.\n\nΔp = m(v_f − v_i) = 0.15 × (−15 − 20) = **−5.25 N·s**\n\nSo 5.25 N·s directed away from the wall.",
  "solutionImage": "images/ch4/ball-wall-solution.png" }
```
The learner works it on paper, taps **Show solution**, then taps **I got it** or
**I missed it**. Write the solution step by step, like a worked example. It needs
`solution` or `solutionImage`; `explain` isn't used.

Every question except `free` should have `explain`. It's shown after every answer,
right or wrong.

### `video`: watch something
```json
{ "type": "video", "title": "Watch: gradient descent", "videoTitle": "Gradient descent, how neural networks learn",
  "video": "https://www.youtube.com/watch?v=IHZwWFHWa-w", "videoStart": 30,
  "text": "Look for the moment the ball stops rolling." }
```
Plays inside the lesson. `text` should say what to look for. See "Videos, code and read-aloud".

### `task`: one thing to do (projects only)
See "Projects".

Unknown `type`s and steps missing a required field are skipped by the app (the
validator reports them as errors), so a typo costs one step, not the lesson.

## Publishing

The phone already has this repo's link (Settings → Lessons, the Physics link).
`calc.json` and `ai.json` are found automatically in the same folder as `physics.json`. Every push
shows up the next time that course is opened, or when you pull down on the course
screen. GitHub can take up to ~5 minutes to serve a new version. Images are downloaded
and saved at the same time, so lessons with pictures work offline afterwards.
