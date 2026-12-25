# Design notes

How the machine works inside, what it was designed for, how it was tested, and what went wrong on the way. To build one you only need the [assembly guide](docs/Turing-machine-assembly-guide.pdf).

**Nothing has been printed yet.** Every result on this page comes from a computer model.

- [Directions](#directions)
- [How it works](#how-it-works)
- [What the design assumes](#what-the-design-assumes)
- [Forces and stresses](#forces-and-stresses)
- [Tests on the final shapes](#tests-on-the-final-shapes)
- [Tolerance budget](#tolerance-budget)
- [What went wrong on the way](#what-went-wrong-on-the-way)
- [Limits](#limits)
- [Source code](#source-code)

## Directions

- x runs across the lanes (all shafts lie along x), y along the tape and the belt, z up.
- z = 0 is the pivot axis of the symbol levers. y = 0 is the line where a bar meets them.
- The crank is on the −x side. A person at the crank looks toward +x and has +y on the left.
- Crank angles count from the rest position (crank arm up), clockwise for that person.
- Lengths are in mm. mu is the friction coefficient. All dimensions are in `cad/params.py`.

## How it works

**A symbol is a lever.** Leaning toward the crank means 0, upright means blank, leaning away means 1. A 3 mm steel ball on a bending PLA strip clicks into one of three notches in the lever. The tape is a row of such levers on a rack. Two more levers hold the state, and one says where the tape goes next.

**A rule is a bar of the belt.** Blue test keys on the bar ask how the levers stand, red write keys put them into a new place, and a yellow key can ring the bell. The keys slide into dovetails.

**Test and write happen in one stroke,** so nothing has to be remembered in between:

1. Two gates hold the bar. They rest on a slider that a groove in the cam disc drives down and up. The gates follow it down by their own weight.
2. If a lever stands under a tooth of a test key, the gates stop 3 to 5 mm deep. The slider goes on alone, and nothing is written.
3. If every lever stands in a gap, the gates go on falling. Between 5.3 and 11.8 mm of depth, a slot in the side plate swings a hook under the slider.
4. From then on the crank pulls the gates down with force, and the write keys push the levers into their new places. The full stroke is 33.8 mm.

**Test keys give way on the way up.** A lever that has just been written may stand under a tooth that was free before. The teeth sit on two thin strips. A lever pushes them against a stiff plate on the way down, and aside on the way up.

**The belt** has 24 bars between chain links that run in grooves of the side plates. An 8-slot Geneva wheel moves it by one bar per turn and locks it the rest of the time. Spring washers brake it, so it does not run on.

**The tape** is moved by a star with four slots that slides on the axle of the tape gear. It sits between two drums that turn in opposite directions. The move lever pushes the star toward one drum or the other, and a pin on that drum turns it by a quarter: the tape moves by one cell. In the middle the star is locked by both drums. After the step a groove that closes brings the move lever back to the middle.

**The bell** is a hammer. The yellow key lifts it on the way down, and it falls on a 5 × 90 mm steel rod on the way up (about 2.8 kHz).

**A catch** on a gear stops the crank within 9.5° if somebody turns it backwards.

**The frame** is held by wedges. Shafts are hexagonal tubes around steel rods. One flat of every tube has a groove and every bore a rib, so nothing can go on in the wrong position.

### One turn

| Crank angle | What moves |
|---|---|
| 2 to 118° | The slider goes down, the gates follow or stay |
| 127 to 216° | Slider and gates go up |
| 220 to 355° | The belt moves by one bar |
| 243 to 333° | The star turns, the tape moves by one cell |
| 354 to 56° | The move lever goes back to the middle |

## What the design assumes

- **Friction** of printed PLA on PLA or steel is usually 0.35 to 0.55. Every joint has to work dry at 0.6. The random tests went from 0.2 to 0.65.
- **Strength** of printed PLA is 45 MPa along the layers and 25 MPa across them.
- **Strain** stays below 1 % where a part bends again and again, and at 0.65 % where it is bent all the time.
- **Printing** with a 0.4 mm nozzle, 0.2 mm layers and no supports. The heights of stacked parts are whole layers.
- **A missed rule is harmless, a wrong one is not.** If a rule that fits is missed, nothing is written and it comes round again one lap later. So wherever a margin had to lean to one side, it leans to the miss.

## Forces and stresses

Friction was set to 0.6 wherever that is the bad case. Scripts: `sim/loads.py`, `sim/stress.py`, `sim/gatefric.py`.

| Question | Result | Limit |
|---|---|---|
| Hand force on the crank, worst moment | 21 N | 25 N is still easy |
| Push of a bar on the levers, all together | up to 31 N | 60 N is still safe |
| Do the gates fall by themselves at 1 turn/s? | up to 0.70 N of friction per gate | 0.10 to 0.15 N expected |
| Can the gate tilt and lock? | friction is 7 % of the driving force, 19 % if a roller sticks | 100 % locks |
| Can the slider lock? | 51 %, 71 % if both rollers stick | 100 % locks |
| Can the moving tape tip a lever over? | 0.01 N | 0.69 N needed |
| Can a key fall out? | 0.03 N when it hangs | 3 to 6 N needed |
| Do the wedges hold? | from a friction of 0.04 on | 0.35 to 0.6 real |
| Crank turned backwards | stops within 9.5°, holds 4.7 Nm | about 2 Nm by hand |

| Part | Load | Stress | Share of the strength |
|---|---|---|---|
| Pin of an inner link, across the layers | 35 N | 15.6 MPa | 62 % |
| Outer link | 35 N | 20.4 MPa | 45 % |
| Star, end of a horn | 15 N | 16.8 MPa | 37 % |
| Belt wheel, end of a slot | 20 N | 14.3 MPa | 32 % |
| Gear tooth, one alone, 3 × the load | | 14.1 MPa | 31 % |
| Lever | 12 N down, 8 N sideways | 9.5 MPa | 21 % |
| Tooth of a belt plate | 35 N | 7.0 MPa | 16 % |
| Slider, hook, crank arm, gate | 30 to 50 N | 3.3 to 6.4 MPa | 7 to 14 % |

| Part that bends | Strain |
|---|---|
| Strip under a lever's ball | 0.79 % |
| Catch | 0.71 % |
| Spring washer, pressed all the time | 0.65 % |
| Strips of a test key | 0.26 % |
| Shank of the bell hammer | 0.26 % |

## Tests on the final shapes

| Test | Script | Cases | Result |
|---|---|---|---|
| Random rules in the physics model, with random friction (0.2 to 0.65), speed (0.3 to 1.5 turns/s), errors and play | `sim/final.py` | 322 runs, 2,572 turns | no fault |
| The four programs in the physics model, until the bell | `sim/fullprog.py` | 278 turns | all correct |
| All parts against all others through full turns | `sim/sweep.py` | 270 positions, six kinds of turns | only the contacts that should be there |
| Every key pair on every lever position, off their place | `sim/keys2d.py` | 3,024 strokes | no wrong match |
| Tape drive with outlines ±0.1 mm | `sim/starphys.py` | 1,080 | no jam |
| Belt wheel with outlines ±0.1 mm | `sim/genevareal.py`, `sim/genevafat.py` | 1,344 | no jam. At +0.14 mm it is the first part to fail |
| Bars thrown into full tilt twice in every stroke | `sim/rollset.py` | 192 runs, 1,535 turns | no fault |
| Belt fed into the drum by hand | `sim/threadin.py` | 19 | the drum always takes it |
| Does every part get to its place? | `cad/steps.py check` | 68 moves | all paths free |
| Printed lines of the slicer against the design, above the first layer | `sim/gdist.py`, `sim/gcheck.py` | 18 plates | 99.9 % of all edges within 0.05 mm. Up to 0.3 mm in single spots where an edge moves inside one layer, and sharp tips come out rounder |

A simulated crank cannot be stopped, so "no wrong result" would not be enough. The random tests also count every run in which a hand would have been stopped as a fault.

All parts of the physics model are stiff, except the spring strips and the toothed ends of the test keys. At first these ends could give way along the belt but not sideways, and 2 of the 192 runs with tilted bars stopped. A printed tooth also gives way sideways, by about 0.5 mm per newton (`sim/keysoft.py`). With that in the model no run stopped, and all numbers in the table come from this version. The strain in the strips reaches 0.4 % in the random runs and 2.2 % in the worst run with tilted bars, where PLA begins to stay bent.

What the tests cannot see: warped prints, weak layers, wet filament, wear, and the real friction of your filament.

## Tolerance budget

Play was measured on the solids, plus 0.1 mm for the place of every printed part. "Worst" means that all errors point to the same bad side, "usual" that they partly cancel (root of the sum of the squares). "Allowed" is the largest error that still worked in the tests. Script: `sim/loads.py`.

| Error in mm | Worst | Usual | Allowed |
|---|---|---|---|
| Key sideways to its lever | 1.20 | 0.58 | 1.3 |
| Bar to state lever, along the belt | 1.29 | 0.67 | 2.5 |
| Bar to tape lever, along the belt | 2.36 | 0.98 | 2.5 |
| Stroke too short, crank side | 1.11 | 0.60 | 1.6 |
| Stroke too short, far side | 1.57 | 0.77 | 1.6 |
| Stroke too deep | 0.86 | 0.62 | 1.3 |
| Gate depth when a rule does not fit | 1.56 | 0.83 | 3.9 |
| Belt stops off the middle | 1.37 | 0.86 | 2.0 |

- **Stroke** (`sim/short.py`): if the whole stroke sits 1.6 mm too high, everything works. At 1.7 there was one fault in 8 runs. From 1.8 on the gates hit the top end of their slots, and the crank would stop.
- **Along the belt** (`sim/keydist.py`): a test key works up to 2.5 mm off its lever in both directions. This includes the play of the tape, up to 1 mm. If a bar stops more than 2.5 mm before the middle of a lever, a rule that fits can be skipped, or the crank stops. If it stops 2.9 mm or more behind the middle, a rule that does not fit can be carried out. In 72 of the random runs the keys stood up to 2.4 mm off.
- **Sideways** (`sim/keys2d.py`): a wrong match needs more than 3.5 mm.

## What went wrong on the way

These ideas and faults were found in the simulation. They may save you time if you change something.

| Idea or fault | What happened | Cure |
|---|---|---|
| A latch: after a match, two cams slide along the crank shaft to the write tracks | Locks itself. The push acts at a radius of 36 mm, the hexagonal shaft holds against it at 7.5 mm, so it only slides below a friction of about 0.2 | Test and write in one stroke, a hook decides |
| Stiff test keys | On the way up they are trapped under a lever that was just written. That is the case for nearly every useful rule | Teeth on thin strips that give way on the way up |
| Bringing the star back to the middle by pushing on it from the side | Jams above a friction of 0.54 | A closing groove that acts on the move lever, which turns on a rod and cannot tilt |
| V-shaped notches in the belt drums | Wedge from a friction of 0.45 on | Plates with four wide teeth that push the link ends |
| Thin studs on the bars | A bar could tilt by 10° and wedge | Full height necks between the links |
| Play of the tape drive | 3 of 54 random runs missed a match: the bar was more than 1.8 mm off its lever | Wider noses and teeth |
| A gate that falls more than 1 mm late | Lands on the hook while it is still swinging, and the crank stops hard | A roller on the pin of the hook, solid gates, and 48 g of steel in the far gate |
| A star that lags by its play | Lock drum and drive pin wedge it. The Geneva wheel of the belt had the same fault | More relief where the pin comes in |
| A bar that bounces and rolls by 3.3° | A test tooth stands beside a lever and wedges it: 2 of 32 runs stopped | The teeth end in a point, so the key gives way |
| Round surfaces on parts that are printed lying down | The slicer let lines hang in the air | These surfaces are cut flat |

## Limits

- **Nine states and 24 rules.** More states need more levers and a wider machine, more rules a longer belt.
- **One tape with 12 usable cells.** More tape segments can be joined, but then the tape sticks out further on both sides. The same star drive could also move the state levers, which would give more tapes. This build has one.
- **About one turn per second.** Above 1.5 turns per second the belt may stop in the wrong place.

## Source code

You need Python 3.11, and for some steps Node.js, ffmpeg, Google Chrome and Bambu Studio. The scripts look for Chrome and Bambu Studio in `/Applications` on a Mac.

```sh
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Start everything with that Python from the project folder:

| Command | Writes |
|---|---|
| `python cad/plates.py pack` | `out/layout.json`: which part lies where on which plate |
| `python cad/plates.py stl` | `out/parts/*.stl` |
| `python cad/plates.py slice [plate numbers]` | `out/plates/*.3mf` and `out/plates.json` (Bambu Studio) |
| `python cad/guide_data.py` | `out/counts.json`, and checks that the steps use every part exactly once |
| `python cad/platepics.py out/pics` | pictures of the plates |
| `python cad/thumbs.py out/thumbs` | pictures of the parts |
| `python cad/guide_pics.py out/steps` | pictures of the building steps |
| `python cad/guide.py` | the assembly guide. It needs all the pictures above |
| `python web/export.py .06` | `web/model.js`: the parts for the 3D page, at most 0.06 mm off |
| `python web/test.py` | nothing. It compares the motion of the page with `cad/kin.py` and runs the programs (Node.js) |
| `web/film.sh how-it-works` and `web/film.sh assembly` | `film/*.mp4` (Node.js, Chrome, ffmpeg) |
| `python web/pictures.py` | pictures and plate links of the page |

- `cad/params.py` has the dimensions, `cad/p_*.py` the parts, `cad/machine.py` puts them together, `cad/kin.py` moves them, `cad/programs.py` has the four programs.
- Every script in `sim/` says at the top what it tests. The results are in `sim/results/`: `core8` and `core9` are the random tests of the final shapes, lower numbers are earlier versions. Random numbers have fixed seeds, so on the same computer a test gives the same result every time.
