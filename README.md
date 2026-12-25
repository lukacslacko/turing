# Hand-cranked Turing machine

[![The machine: a cream frame with yellow gears, a red cam disc and a belt full of blue and red keys](docs/machine.jpg)](https://lukacslacko.github.io/turing/)

A mechanical Turing machine, 3D printed in PLA and driven by a hand crank. One turn tries one rule. If the rule fits the state and the symbol on the tape, the same turn writes the new symbol, sets the new state and moves the tape.

**[Run it in your browser](https://lukacslacko.github.io/turing/)** · [Assembly guide (PDF)](docs/Turing-machine-assembly-guide.pdf) · [Film: how it works](https://lukacslacko.github.io/turing/film/how-it-works.mp4) · [Film: assembly](https://lukacslacko.github.io/turing/film/assembly.mp4)

> [!IMPORTANT]
> Nothing has been printed yet. The machine was designed and tested on the computer only. If you want to try it, print the fit test first: it takes two hours and shows if your printer makes the joints as tight as they should be.

## What it can do

- Three symbols on the tape: blank, 0 and 1
- Nine states: two levers with three positions each
- 24 rules on a belt. The keys of a rule sit on dovetails, so you can program it by hand
- A tape with 12 usable cells
- A bell that any rule can ring, for example to say that it is done
- Four programs to start with: add one, busy beaver (2 states, 3 symbols), even or odd, and sort

It is made for about one turn per second. More states need a wider machine, more rules a longer belt.

## What you need

- A Bambu Lab P1S, or another printer with a 256 mm bed and a 0.4 mm nozzle
- 2.4 kg of PLA in cream, yellow, blue, red and black: 73 hours on 15 plates
- One metre each of 4, 5 and 8 mm steel rod, cut into 30 pieces
- 19 steel balls of 3 mm and one of 5 mm

There are no screws, no metal springs and no bearings.

## How to build it

1. Read the first pages of the [assembly guide](docs/Turing-machine-assembly-guide.pdf).
2. Print [`out/plates/00_fit_test.3mf`](out/plates/00_fit_test.3mf) (2 h 11, 67 g) and try the joints as shown on page 7.
3. Print plates 01 to 15. Plates 16 and 17 are extra keys for longer programs.
4. Follow the 24 steps in the guide. The [3D model](https://lukacslacko.github.io/turing/) plays the same steps under "Build it".

## What is in here

| Folder | Content |
|---|---|
| [`docs/`](docs) | Assembly guide |
| [`out/plates/`](out/plates) | 18 sliced Bambu Studio projects for the P1S |
| [`out/parts/`](out/parts) | Every part as an STL. The number at the end of the name is how many you need |
| [`web/`](web) | The 3D model. It also works without internet: open `web/index.html` |
| [`film/`](film) | Two films, made with the same 3D model |
| [`cad/`](cad), [`sim/`](sim) | Python source of the parts, the plates and the guide, and the simulations |
| [`DESIGN.md`](DESIGN.md) | How it works inside, test results, tolerances, and how to rebuild everything |

## License

[MIT](LICENSE). The font Rubik in `docs/fonts` has its own license, the [SIL Open Font License](docs/fonts/OFL.txt).
