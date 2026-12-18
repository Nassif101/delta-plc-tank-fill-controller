# Commissioning checklist

Work through this in order. Steps 1–6 are done with the **pump breaker OFF**: the PLC, the
valves and the contactor coil are powered, the motor is not. Keep a pen handy: step 13
records the final parameter values.

Watch these registers in the PLC software's monitor table throughout: **D100** (irrigation
zone), **D101** (home), **D102** (pool), **D103** (pump), **D110** (fault code), **D111**
(dry-well count). The meanings are in [register-map.md](register-map.md).

## Pump breaker OFF

1. **Inputs.** For each input in [io-map.md](io-map.md), operate the device and check that the
   PLC input LED and the monitor table follow:
   - [ ] X0 e-stop: **on when released**, off when pressed (NC contact)
   - [ ] X1 / X2 selector: Auto gives X1 only, Manual gives X2 only, Off gives neither
   - [ ] X3 mains sense
   - [ ] X5 / X6 floats: **on when the tank needs water**
   - [ ] X4 home pipe flow switch and X21 irrigation pipe flow switch: work each one by hand
         if it allows it; otherwise check it at step 7
   - [ ] X7 reset, X20 pool button
   - [ ] X22 overload aux (trip the overload by hand with its test button)
   - [ ] X23 contactor aux (push the contactor in by hand, power off)
   - [ ] Confirm the expansion inputs really are X20 and up
2. **Outputs.** In STOP mode, force Y0–Y5 one at a time and check the right relay, valve, buzzer
   or light responds. Clear every force afterwards.
3. **Hard-wired e-stop.** With the PLC in STOP and Y0 forced on, press the e-stop: the contactor
   must drop with no help from the PLC. Do the same with the overload test button.
4. **Selector.** PLC in RUN. Check Manual (D110 = 0, outputs off) and Off. Bridge X1 and X2
   together briefly to check that fault **5** and the buzzer appear.
5. **Contactor check.** Selector to Auto, pump breaker still off, irrigation float calling.
   Expect:
   - the valve opens;
   - about 5 s later Y0 comes on and the contactor pulls in (coil only);
   - the auxiliary X23 follows;
   - with no flow, **D103 goes to 3** after 25 s: dry well, fault code **20**, slow blink.

   That proves the flow check. Press reset and set the float to "full".
6. **Contactor failure.** Remove the contactor coil wire (or the coil's fuse) and call for
   water. After Y0 comes on, fault **3** must appear within about 1 s. Restore the wire and
   press reset.

## Pump breaker ON

7. **First wet fill, each tank on its own.** Shorten the waits for commissioning:
   - set D513/D514 (refill delay) to 0;
   - set D508 (min off) to 300 (30 s);
   - watch D100/D101 step 1 → 2 → 3 (opening, proving, filling).

   Check that the tank's own flow switch (X4 home, X21 irrigation) turns on while its valve
   is open and goes off after the pump stops, and that the pump stops **before** the valve
   closes.
8. **Both tanks together.** Let them fill together for at least a minute. If fault **7** or
   **8** appears although the valves are open, one tank is taking most of the water and the
   other pipe's flow is too low for its switch. Then satisfy one float: its valve must close
   without the pump stopping.
9. **Pool.** Press the pool button: the pool valve opens, then the pump starts. While a tank is
   filling, the pool valve opens first and the tank valve closes about 5 s later, with **no
   pump stop**. Press again: the pump stops, and the valve closes 3 s later.

   **Watch the water during this test.** The pool has no dry-well protection until the pump or
   pool flow switch is installed. Only the time limit D519 (30 min) ends the run.
10. **Dry well (only if a hand valve can starve the pump safely).** Close it during a tank
    fill (not a pool fill: that is not checked yet). The
    pump must stop 5 s after flow is lost (D103 = 3, code 20). Open it again: the pump retries
    after D510 (30 min by default; lower it for the test).

    For the surging check, open and close it so that flow stops for 2 to 4 s at a time. The
    pump must stop at the fifth gap (D103 = 3, code 21). D112 shows the gaps counted so far.
    If code 21 appears in normal use although the well is full, a flow switch is chattering:
    adjust the switch, or raise D523 or D524.
11. **Valve fault.** If the plumbing allows, fill both tanks and isolate the home branch by
    hand. Fault **8** must appear about 25 s later (or 5 s if it was already filling), with the
    irrigation tank still filling.
12. **Mains.** Switch the pump mains off mid-fill: everything stops, with no fault. Switch it
    back on: nothing starts until 60 s have passed **and** the minimum off time is over.
13. **Restore and record the parameters.** Put D508 back to 1800 and D513/D514 back to 15, or
    to the values you have chosen. Write the final values here:

| Register | Parameter | Final value |
|---|---|---|
| D500 | Float debounce | |
| D501 | Valve-open delay | |
| D502 | Valve-close delay | |
| D503 | Flow-prove time | |
| D504 | Flow-loss time | |
| D507 | Mains-stable time | |
| D508 | Minimum off time | |
| D509 | Max starts per hour | |
| D510 | Dry-well retry delay | |
| D511 | Dry-well max retries | |
| D513 / D514 | Refill delay irrigation / home | |
| D515 / D516 | Overrun irrigation / home | |
| D517 / D518 | Fill timeout irrigation / home | |
| D519 | Pool max run | |
| D523 / D524 / D525 | Surging: gap length / number of gaps / window | |
| D520 / D521 / D522 | Irrigation / pool / pump flow switch installed (1 / 0 / 0 for now) | |

14. **Power-cycle the PLC** and check the values above were kept. If they reset to defaults,
    the latched register range does not include D500–D549 (see README).
15. **Floats.** Confirm on site whether the floats are single-level. If one has room below the
    overflow, an overrun time (D515/D516) can make each fill longer.

## Later: adding the pump or pool flow switch

1. Wire the switch: pump discharge to **X24**, pool pipe to **X25**.
2. Run the pump and check that the input turns on with flow and off without it.
3. Set **D522 = 1** (pump) or **D521 = 1** (pool).
4. Repeat step 9, and repeat step 10 with a pool fill: it must now stop as a dry well.
5. Raise D519 (pool maximum run) if 30 min is too short.
