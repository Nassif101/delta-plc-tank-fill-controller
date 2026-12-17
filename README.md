# Water tank fill controller (Delta DVP-14SS2 + DVP-16SP)

PLC program that fills an irrigation tank, a home tank and a pool from one 3 hp submersible
pump. It does this safely: valve before pump, pump stopped before the last valve closes, flow
proving, dry-well retry and lockout, contactor and overload checks, a limit on starts per hour,
and pool priority with a hand-over that keeps the pump running.

- Wiring table: [docs/io-map.md](docs/io-map.md)
- Every register, parameter, state number and fault code: [docs/register-map.md](docs/register-map.md)
- First power-up and test checklist: [docs/commissioning.md](docs/commissioning.md)
- The program itself: [plc/program.il](plc/program.il) (instruction list) and [plc/ladder.md](plc/ladder.md) (rung by rung)

## The panel

| Inside | Front door |
|---|---|
| ![Inside of the control panel](docs/images/panel-inside.jpg) | ![Front door of the control panel](docs/images/panel-front.jpg) |

- **Control:** Delta DVP-14SS2 PLC (8 inputs X0–X7, 6 outputs Y0–Y5); a DVP-16SP expansion
  adds X20–X27 and Y20–Y27.
- **Interposing relays:** plug-in relays for the contactor, the three solenoid valves, the
  float switches, the flow switches and the mains-sense relay.
- **Pump starter:** LS MC-32a contactor with an MT-32 thermal overload, for a 3 hp
  single-phase submersible pump (run, start and neutral wires).
- **Protection:** main isolator, an RCBO, MCBs, and a 24 V DC supply for the PLC.
- **Front door:**
  - signal lamps;
  - pool-fill and reset push buttons;
  - Auto/Off/Manual selector;
  - emergency stop;
  - buzzer.

## What it does

- **Auto:** each tank's float switch calls for water. After a refill delay, its valve opens;
  5 s later the pump starts. Flow must be proven within 25 s. When the float is satisfied, the
  pump stops first and the valve closes 3 s later. Both tanks can fill together.
- **Pool:** one press starts a pool fill and a second press stops it. The pool takes priority
  over the tanks: its valve opens before the tank valves close, so the pump never stops during
  the hand-over. A maximum run time ends it.
- **Manual:** the PLC releases every output. Independent hard-wired switches run the pump and
  valves.
- **Off:** orderly stop.
- **Protection:**
  - dry-well detection with timed retries, then lockout;
  - a pipe-flow check for each valve, which tells a broken valve apart from an empty well;
  - contactor failed-to-close and welded-contact detection;
  - overload;
  - minimum off time and a starts-per-hour limit;
  - fill timeouts;
  - restart only after mains has been stable for a set time;
  - latched faults with a buzzer, a fault light and a numeric fault code.

## How this repository works

The program is written **once**, as ladder rungs described in Python (`sim/program/`). From that
one source:

- the **simulator** (`sim/ladder/engine.py`) runs the rungs scan by scan, the way the PLC does.
  About 100 scenario tests drive it through a model of the pump, contactor, valves and flow
  switches (`sim/plant.py`), and check on every scan that the pump never runs with every valve
  closed;
- the **exporter** prints the same rungs as `plc/program.il` (instruction list) and
  `plc/ladder.md` (rung-by-rung listing for typing in as ladder).

**Rule: change the program in `sim/program/`, never in ISPSoft.** Then run the tests,
regenerate, and load the new file. A test fails if the generated files are out of date.

```sh
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python pytest   # once
.venv/bin/python -m pytest            # run every scenario test
.venv/bin/python -m sim.export        # regenerate plc/ and docs/ files
```

## Getting the program into the PLC

ISPSoft and WPLSoft (Delta's free PLC software) run on Windows only. Use a Windows PC or a
Windows virtual machine on the Mac (Parallels, VMware Fusion or UTM).

1. Connect to the PLC's programming port with Delta's programming cable (for example
   DVPACAB2A30), or a USB-to-RS-232 mini-DIN adapter. The communication defaults are usually
   9600 baud, 7 data bits, even parity, 1 stop bit, ASCII, station 1. Check them in COMMGR or WPLSoft.
2. Create a project for DVP-14SS2 and add the DVP-16SP expansion in the I/O configuration.
3. Enter the program in one of two ways:
   - **Instruction list:** open the instruction (IL) editor, paste the contents of
     `plc/program.il` (the `;` lines are comments: drop them if the editor refuses them), then
     convert to ladder to view it as rungs. WPLSoft's instruction mode accepts typed mnemonics
     directly.
   - **By hand as ladder:** follow `plc/ladder.md`. Each rung shows its contacts, its outputs and
     the same rung as IL to check against.
4. Compile, download, then put the PLC in RUN. On first run every parameter is loaded with its
   default.
5. Save the PLC software's project file into `plc/ispsoft/` so it is kept with the source.

### Verify on the real PLC before relying on it

The simulator follows Delta DVP behaviour as documented, but confirm these points on your PLC
and firmware (they are also in the commissioning checklist):

- [ ] Expansion I/O addresses start at **X20/Y20** (pool button X20, pump flow switch X24, pool flow switch X25).
- [ ] **M8013** is a 1 s clock pulse and **M8014** a 1 min clock pulse.
- [ ] Compare contacts (`LD=`, `AND>=`, `OR<>` …) on D and T operands are accepted by the DVP-SS2.
- [ ] **D500–D549 are retentive** (latched) by default. If not, set the latched range to include
      them in the PLC parameters, or every power-up will reload the defaults.
- [ ] Timers T0–T199 are 100 ms timers.
- [ ] A rising-edge contact (`LDP`) does not fire on the first scan when its input is already on.
      Watch the pool button and reset at power-up.
- [ ] No "double coil" warning on compile.
