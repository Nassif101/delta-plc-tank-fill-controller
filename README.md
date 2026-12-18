# Water tank fill controller (Delta DVP-14SS2 + DVP-16SP)

PLC program that fills an irrigation tank, a home tank and a pool from one 3 hp submersible
pump. It does this safely: valve before pump, pump stopped before the last valve closes, flow
proving, dry-well retry and lockout, contactor and overload checks, a limit on starts per hour,
and pool priority with a hand-over that keeps the pump running.

- Wiring table: [docs/io-map.md](docs/io-map.md)
- Every register, parameter, state number and fault code: [docs/register-map.md](docs/register-map.md)
- First power-up and test checklist: [docs/commissioning.md](docs/commissioning.md)
- The program itself, three equivalent views of the same rungs:
  - [plc/ladder.md](plc/ladder.md): classic ladder drawings, rung by rung
  - [plc/program.il](plc/program.il): instruction list (Delta mnemonics)
  - [plc/program.st](plc/program.st): IEC 61131-3 Structured Text with readable names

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
  - surging-well detection: flow that keeps coming and going also stops the pump, so a slow
    well can refill;
  - a flow check on both tank pipes (see "Flow switches" below for what each one covers);
  - contactor failed-to-close and welded-contact detection;
  - overload;
  - minimum off time and a starts-per-hour limit;
  - fill timeouts;
  - restart only after mains has been stable for a set time;
  - latched faults with a buzzer, a fault light and a numeric fault code.

### Flow switches: what is installed now, and what comes later

The program is set up for flow switches on the **two tank pipes only**. The pump and pool
switches can be added later without reprogramming: wire the switch, then change its setting.

| Flow switch | Input | Setting | Default |
|---|---|---|---|
| Home tank pipe | X4 | always on | installed |
| Irrigation tank pipe | X21 | D520 | 1 = installed |
| Pool pipe | X25 | D521 | 0 = later |
| Pump discharge | X24 | D522 | 0 = later |

Until the pump or pool switch is added:

- **The pool has no dry-well protection.** Nothing can see water flowing to the pool, so a
  pool fill is limited only by its maximum run time (D519, 30 min by default). **Stay nearby
  while the pool fills**: a submersible pump can be damaged within minutes of running dry.
- **The tanks are protected.** No flow for 25 s after the start, or for 5 s during a fill,
  stops the pump as a dry well.
- **Surging flow is caught too.** Five gaps of 1 s or more within 2 minutes stop the pump
  (info code 21), and it retries after the normal delay (D510, 30 min). Five minutes of steady
  flow clears the failure count, so a slow well fills the tank in batches. The limits are D523
  (gap length), D524 (number of gaps) and D525 (window).
- **One tank filling alone:** an empty well and a valve that did not open look the same.
  Both are reported as a dry well.
- **Both tanks filling:** if only one pipe has no flow, that tank faults (7 or 8) and the
  other carries on.

Set D521 or D522 to 1 only after its switch is wired and tested. With D522 = 1, every fill is
checked at the pump, including the pool. You can then raise D519 again.

## How this repository works

The program is written **once**, as ladder rungs described in Python (`sim/program/`). From that
one source:

- the **simulator** (`sim/ladder/engine.py`) runs the rungs scan by scan, the way the PLC does.
  The scenario tests drive it through a model of the pump, contactor, valves and flow
  switches (`sim/plant.py`), and check on every scan that the pump never runs with every valve
  closed;
- the **exporters** print the same rungs as:
  - `plc/ladder.md`, a classic rail-and-rung drawing of every rung, with the address above and
    the name below each contact and coil;
  - `plc/program.il`, the instruction list;
  - `plc/program.st`, Structured Text. Two checks cover it:
    - **Lockstep:** the generated ST runs beside the ladder simulator through scripted and
      random scenarios. The test fails if any named bit, register or timer output differs on
      any scan. Timer current values and the system clock bits are not compared.
    - **Standard timers:** the tank, pump, pool and zone-fault scenario tests also run with the
      ST as the PLC using standard IEC timers (`SIM_PLC=st-iec`).

**Rule: change the program in `sim/program/`, never in WPLSoft or ISPSoft.** Then run the tests,
regenerate, and load the new file. A test fails if the generated files are out of date.

```sh
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python pytest   # once
.venv/bin/python -m pytest            # run every scenario test
.venv/bin/python -m sim.export        # regenerate plc/ and docs/ files
```

## Getting the program into the PLC

Use **WPLSoft** (free from Delta, Windows only). ISPSoft offers no instruction list (IL) for the
DVP-SS2, so `plc/program.il` cannot go in there. On a Mac, use a Windows virtual machine
(Parallels, VMware Fusion or UTM).

1. Connect to the PLC's programming port with Delta's programming cable (for example
   DVPACAB2A30), or a USB-to-RS-232 mini-DIN adapter. The communication defaults are usually
   9600 baud, 7 data bits, even parity, 1 stop bit, ASCII, station 1. Check them in COMMGR or WPLSoft.
2. In WPLSoft, create a new project and choose **SS2** as the PLC type.
3. Open **View > Instruction List** and enter the instructions from `plc/program.il`, in order.
   Skip the lines that start with `;`: they are comments. WPLSoft has no text file import that we
   know of, so `tools/wplsoft/type-il.bat` can type them for you:
   - Copy the whole repository folder to the Windows PC.
   - In WPLSoft, turn off **Options > Prompt to Edit Device Comment**.
   - Double-click `type-il.bat`, press Enter to start at number 1, and type `5` for a first trial.
   - Click once on the first line of the instruction list, then leave the mouse and keyboard alone.
     Hold Esc to stop.
   - If the five lines are right, run it again from number 6 for the rest. If it stops, it says why
     and which number to resume from.
   - Details of each run are written to `tools/wplsoft/type-il.log`.
   - The script is tested against a fake WPLSoft only, so do not skip the comparison in step 4.
4. Choose **Compiler > Instruction => Ladder** (Ctrl+F10) and compare every rung with
   `plc/ladder.md`. A single wrong contact can disable a protection. Names and comments do not
   carry over, so keep `ladder.md` open beside it.
5. Download, then put the PLC in RUN. On first run every parameter is loaded with its default.
6. Save the project file into `plc/wplsoft/` so it is kept with the source.

To work in ISPSoft instead, open the WPLSoft `.dvp` file there and let it convert, or draw the
rungs by hand from `plc/ladder.md`.

### The Structured Text version

`plc/program.st` is one ST program, `TankFillController`, with the same logic as the ladder,
rung for rung. Each rung appears as a `(* rung N *)` comment matching `ladder.md`.
Variables have readable names (`Contactor`, `StatePump`, `ParMainsStable`), and each
declaration's comment gives its Delta address (`Y0`, `D103`, `D507`), so it lines up with the
register map.

- **On the Delta:** not possible with the DVP-SS2. ISPSoft offers only LD and SFC for it, so use
  the instruction list or the ladder. `Clock1s` / `Clock1min` are Delta's M1013 / M1014.
- **On another PLC** (CODESYS, OpenPLC and others):
  - run it in a cyclic task;
  - drive `Clock1s` / `Clock1min` from that PLC's 1 s / 1 min clock bits (50 % duty);
  - map the I/O variables to its inputs and outputs.
- **Timing details:**
  - Timers are standard `TON` blocks. Presets in tenths of a second are converted with
    `DINT_TO_TIME(INT_TO_DINT(Par) * 100)`.
  - Edge contacts are `R_TRIG` / `F_TRIG` blocks, primed on the first scan so they never pulse
    on it, as on the Delta.

### Verify on the real PLC before relying on it

The simulator follows Delta DVP behaviour as documented, but confirm these points on your PLC
and firmware (they are also in the commissioning checklist):

- [ ] Expansion I/O addresses start at **X20/Y20** (pool button X20, irrigation flow switch X21).
- [ ] **M1013** is a 1 s clock pulse and **M1014** a 1 min clock pulse.
- [ ] Compare contacts (`LD=`, `AND>=`, `OR<>` …) on D and T operands are accepted by the DVP-SS2.
- [ ] **D500–D549 are retentive** (latched) by default. If not, set the latched range to include
      them in the PLC parameters, or every power-up will reload the defaults.
- [ ] Timers T0–T126 are 100 ms timers (the program uses T0–T49).
- [ ] A rising-edge contact (`LDP`) does not fire on the first scan when its input is already on.
      Watch the pool button and reset at power-up.
- [ ] No "double coil" warning on compile.

## Known limitations

Found in the design or the final code review and accepted for now. Each is a candidate for a
later change.

- **A PLC restart forgets pump history.** After the PLC itself loses power, the minimum off
  time is waived and the starts-per-hour count starts from zero. The 60 s mains-stable wait
  still applies. This only matters if the PLC's supply fails together with the pump mains.
- **A fault already present at power-up is quiet.** For example, the e-stop pressed or the
  overload tripped while the PLC starts: the fault light shows steady with no buzzer, which
  looks "acknowledged". The fault code (D110) is still correct. This depends on how the real
  DVP treats edge contacts on the first scan; check during commissioning.
- **No debounce on the "selector both on" fault (5).** A selector that briefly closes both
  contacts while turning (make-before-break) would sound the buzzer on every mode change.
  The usual break-before-make selector is fine.
- **The pool has no dry-well protection yet.** It is limited by time only (D519, 30 min)
  until the pump or pool flow switch is installed. See "Flow switches" above.
- **One stuck valve reads as a dry well.** With only one zone open, a valve that never opens
  starves the pump, so it shows as a dry well (info 20, then fault 6) rather than a valve
  fault. With two zones open, the pipe flow switch identifies the bad valve (faults 7/8/11).
- **Floats are single-level.** The start differential comes from the refill delay (and the
  optional overrun), not from the float. Confirm the floats on site.
- **The test harness allows one scan of "pump on, no valve".** The program never needs it,
  and it checks the PLC output, not the physical contactor. A stricter check would also
  catch a valve closing under a running pump.
- **The ST version has never been compiled.** No IEC compiler (CODESYS, ISPSoft, MATIEC)
  has been run on `plc/program.st` yet. Expect to fix small dialect issues on first import.
  For example, `Fault6Present := NOT TRUE;` may draw a constant-expression warning.
- **ST timers can end one scan later than the Delta.** A standard IEC `TON` reports ET = 0
  on the scan it is enabled, so every timer finishes up to one scan (one cycle time) after
  the Delta TMR would. The scenario tests pass with this.
- **ST restarts differ from the Delta.**
  - `FirstScan` is only TRUE after a download or a cold/warm start. On CODESYS, going from
    STOP to RUN does not set it again, and `TON` timers that were running jump by the whole
    stopped time. For example, the flow-prove timer can finish at once and record a
    dry-well event. On the Delta, M1002 pulses on every STOP to RUN.
  - If you port the ST, use the runtime's own first-cycle flag, or avoid STOP/RUN while the
    pump runs.
- **ST clock inputs must be wired.** `Clock1s` / `Clock1min` must be driven by the PLC's
  clock bits. If they are left unconnected, nothing warns you, and the minute counters
  freeze. The refill delay, overrun, fill timeouts (faults 9/10), pool maximum run and
  starts-per-hour ageing would then never advance.
- **Delta details are not yet verified on hardware:** see "Verify on the real PLC" above. Also: the DVP-16SP expansion is needed for X20–X25 (pool
  button, irrigation flow switch, overload and contactor auxiliaries, and later the pump and
  pool flow switches).
