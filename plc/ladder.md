# Tank fill controller — ladder listing

Generated file: do not edit. Each rung shows its condition (contacts left to right),
its outputs, and the same rung as instruction list. ↑ = rising edge, ↓ = falling edge,
[a op b] = compare contact.

### Rung 1 — first power-up: load parameter defaults

`M8002 AND [D549 <> K12345]`

- → MOV K30 D500
- → MOV K50 D501
- → MOV K30 D502
- → MOV K250 D503
- → MOV K50 D504
- → MOV K10 D505
- → MOV K20 D506
- → MOV K600 D507
- → MOV K1800 D508
- → MOV K6 D509
- → MOV K18000 D510
- → MOV K3 D511
- → MOV K3000 D512
- → MOV K15 D513
- → MOV K15 D514
- → MOV K0 D515
- → MOV K0 D516
- → MOV K180 D517
- → MOV K120 D518
- → MOV K120 D519
- → MOV K0 D520
- → MOV K0 D521
- → MOV K12345 D549

```
LD M8002
AND<> D549 K12345
MOV K30 D500
MOV K50 D501
MOV K30 D502
MOV K250 D503
MOV K50 D504
MOV K10 D505
MOV K20 D506
MOV K600 D507
MOV K1800 D508
MOV K6 D509
MOV K18000 D510
MOV K3 D511
MOV K3000 D512
MOV K15 D513
MOV K15 D514
MOV K0 D515
MOV K0 D516
MOV K180 D517
MOV K120 D518
MOV K120 D519
MOV K0 D520
MOV K0 D521
MOV K12345 D549
```

### Rung 2 — float_debounce out of range 0..600: restore default

`[D500 < K0] OR [D500 > K600]`

- → MOV K30 D500

```
LD< D500 K0
OR> D500 K600
MOV K30 D500
```

### Rung 3 — valve_open_delay out of range 10..600: restore default

`[D501 < K10] OR [D501 > K600]`

- → MOV K50 D501

```
LD< D501 K10
OR> D501 K600
MOV K50 D501
```

### Rung 4 — valve_close_delay out of range 0..600: restore default

`[D502 < K0] OR [D502 > K600]`

- → MOV K30 D502

```
LD< D502 K0
OR> D502 K600
MOV K30 D502
```

### Rung 5 — flow_prove out of range 50..1800: restore default

`[D503 < K50] OR [D503 > K1800]`

- → MOV K250 D503

```
LD< D503 K50
OR> D503 K1800
MOV K250 D503
```

### Rung 6 — flow_loss out of range 10..600: restore default

`[D504 < K10] OR [D504 > K600]`

- → MOV K50 D504

```
LD< D504 K10
OR> D504 K600
MOV K50 D504
```

### Rung 7 — contactor_feedback out of range 5..100: restore default

`[D505 < K5] OR [D505 > K100]`

- → MOV K10 D505

```
LD< D505 K5
OR> D505 K100
MOV K10 D505
```

### Rung 8 — welded_check out of range 5..100: restore default

`[D506 < K5] OR [D506 > K100]`

- → MOV K20 D506

```
LD< D506 K5
OR> D506 K100
MOV K20 D506
```

### Rung 9 — mains_stable out of range 0..6000: restore default

`[D507 < K0] OR [D507 > K6000]`

- → MOV K600 D507

```
LD< D507 K0
OR> D507 K6000
MOV K600 D507
```

### Rung 10 — min_off out of range 0..18000: restore default

`[D508 < K0] OR [D508 > K18000]`

- → MOV K1800 D508

```
LD< D508 K0
OR> D508 K18000
MOV K1800 D508
```

### Rung 11 — max_starts_per_hour out of range 1..10: restore default

`[D509 < K1] OR [D509 > K10]`

- → MOV K6 D509

```
LD< D509 K1
OR> D509 K10
MOV K6 D509
```

### Rung 12 — dry_retry_delay out of range 600..32000: restore default

`[D510 < K600] OR [D510 > K32000]`

- → MOV K18000 D510

```
LD< D510 K600
OR> D510 K32000
MOV K18000 D510
```

### Rung 13 — dry_max_retries out of range 1..10: restore default

`[D511 < K1] OR [D511 > K10]`

- → MOV K3 D511

```
LD< D511 K1
OR> D511 K10
MOV K3 D511
```

### Rung 14 — good_run out of range 100..32000: restore default

`[D512 < K100] OR [D512 > K32000]`

- → MOV K3000 D512

```
LD< D512 K100
OR> D512 K32000
MOV K3000 D512
```

### Rung 15 — refill_delay_irr out of range 0..240: restore default

`[D513 < K0] OR [D513 > K240]`

- → MOV K15 D513

```
LD< D513 K0
OR> D513 K240
MOV K15 D513
```

### Rung 16 — refill_delay_home out of range 0..240: restore default

`[D514 < K0] OR [D514 > K240]`

- → MOV K15 D514

```
LD< D514 K0
OR> D514 K240
MOV K15 D514
```

### Rung 17 — overrun_irr out of range 0..60: restore default

`[D515 < K0] OR [D515 > K60]`

- → MOV K0 D515

```
LD< D515 K0
OR> D515 K60
MOV K0 D515
```

### Rung 18 — overrun_home out of range 0..60: restore default

`[D516 < K0] OR [D516 > K60]`

- → MOV K0 D516

```
LD< D516 K0
OR> D516 K60
MOV K0 D516
```

### Rung 19 — fill_timeout_irr out of range 5..1440: restore default

`[D517 < K5] OR [D517 > K1440]`

- → MOV K180 D517

```
LD< D517 K5
OR> D517 K1440
MOV K180 D517
```

### Rung 20 — fill_timeout_home out of range 5..1440: restore default

`[D518 < K5] OR [D518 > K1440]`

- → MOV K120 D518

```
LD< D518 K5
OR> D518 K1440
MOV K120 D518
```

### Rung 21 — pool_max_run out of range 5..1440: restore default

`[D519 < K5] OR [D519 > K1440]`

- → MOV K120 D519

```
LD< D519 K5
OR> D519 K1440
MOV K120 D519
```

### Rung 22 — irr_flow_switch_installed out of range 0..1: restore default

`[D520 < K0] OR [D520 > K1]`

- → MOV K0 D520

```
LD< D520 K0
OR> D520 K1
MOV K0 D520
```

### Rung 23 — pool_flow_switch_installed out of range 0..1: restore default

`[D521 < K0] OR [D521 > K1]`

- → MOV K0 D521

```
LD< D521 K0
OR> D521 K1
MOV K0 D521
```

### Rung 24 — mode AUTO

`X1 AND NOT X2`

- → OUT M0

```
LD X1
ANI X2
OUT M0
```

### Rung 25 — mode MANUAL

`NOT X1 AND X2`

- → OUT M1

```
LDI X1
AND X2
OUT M1
```

### Rung 26 — mode OFF

`NOT X1 AND NOT X2`

- → OUT M2

```
LDI X1
ANI X2
OUT M2
```

### Rung 27 — selector fault

`X1 AND X2`

- → OUT M3

```
LD X1
AND X2
OUT M3
```

### Rung 28 — hard stop: outputs off at once

`M1 OR M3 OR NOT X0 OR NOT X3`

- → OUT M4

```
LD M1
OR M3
ORI X0
ORI X3
OUT M4
```

### Rung 29 — mains-stable timer

`X3`

- → TMR T0 D507

```
LD X3
TMR T0 D507
```

### Rung 30 — mains stable

`T0`

- → OUT M5

```
LD T0
OUT M5
```

### Rung 31 — reset button pressed

`↑X7`

- → OUT M20

```
LDP X7
OUT M20
```

### Rung 32 — fault 1: Emergency stop

`NOT X0`

- → SET M201

```
LDI X0
SET M201
```

### Rung 33 — fault 1: condition still present

`NOT X0`

- → OUT M241

```
LDI X0
OUT M241
```

### Rung 34 — fault 1: cleared by reset

`M20 AND NOT M241`

- → RST M201

```
LD M20
ANI M241
RST M201
```

### Rung 35 — fault 2: Thermal overload

`X22`

- → SET M202

```
LD X22
SET M202
```

### Rung 36 — fault 2: condition still present

`X22`

- → OUT M242

```
LD X22
OUT M242
```

### Rung 37 — fault 2: cleared by reset

`M20 AND NOT M242`

- → RST M202

```
LD M20
ANI M242
RST M202
```

### Rung 38 — fault 5: selector both on (not latched)

`M3`

- → OUT M205

```
LD M3
OUT M205
```

### Rung 39 — pool: button pressed (AUTO only)

`↑X20 AND M0 AND X0`

- → OUT M142

```
LDP X20
AND M0
AND X0
OUT M142
```

### Rung 40 — pool: press while running

`M142 AND M120`

- → OUT M143

```
LD M142
AND M120
OUT M143
```

### Rung 41 — pool: start request

`M142 AND NOT M120`

- → SET M120

```
LD M142
ANI M120
SET M120
```

### Rung 42 — pool: count run minutes

`[D102 = K3] AND ↑M8014`

- → INC D128

```
LD= D102 K3
ANDP M8014
INC D128
```

### Rung 43 — pool: run minutes reset

`NOT M120`

- → MOV K0 D128

```
LDI M120
MOV K0 D128
```

### Rung 44 — pool: request ends (press, max time, mode, mains, e-stop, dry well, lockout, pool fault)

`M143 OR [D128 >= D519] OR NOT M0 OR NOT X3 OR NOT X0 OR M158 OR [D103 = K9] OR M127`

- → RST M120

```
LD M143
OR>= D128 D519
ORI M0
ORI X3
ORI X0
OR M158
OR= D103 K9
OR M127
RST M120
```

### Rung 45 — pool has priority: tanks yield

`M120`

- → OUT M140

```
LD M120
OUT M140
```

### Rung 46 — irr: float on debounce

`X5`

- → TMR T10 D500

```
LD X5
TMR T10 D500
```

### Rung 47 — irr: float off debounce

`NOT X5`

- → TMR T11 D500

```
LDI X5
TMR T11 D500
```

### Rung 48 — irr: float calls

`T10`

- → SET M103

```
LD T10
SET M103
```

### Rung 49 — irr: float satisfied

`T11`

- → RST M103

```
LD T11
RST M103
```

### Rung 50 — irr: count refill minutes

`M103 AND NOT M100 AND ↑M8014`

- → INC D120

```
LD M103
ANI M100
ANDP M8014
INC D120
```

### Rung 51 — irr: refill count reset

`NOT M103`

- → MOV K0 D120

```
LDI M103
MOV K0 D120
```

### Rung 52 — irr: request after refill delay, or at once if the pump already runs

`M103 AND ([D120 >= D513] OR M153)`

- → SET M100

```
LD M103
LD>= D120 D513
OR M153
ANB
SET M100
```

### Rung 53 — irr: count overrun minutes

`NOT M103 AND M100 AND ↑M8014`

- → INC D123

```
LDI M103
AND M100
ANDP M8014
INC D123
```

### Rung 54 — irr: overrun count reset

`M103`

- → MOV K0 D123

```
LD M103
MOV K0 D123
```

### Rung 55 — irr: request ends after overrun

`NOT M103 AND [D123 >= D515]`

- → RST M100

```
LDI M103
AND>= D123 D515
RST M100
```

### Rung 56 — home: float on debounce

`X6`

- → TMR T20 D500

```
LD X6
TMR T20 D500
```

### Rung 57 — home: float off debounce

`NOT X6`

- → TMR T21 D500

```
LDI X6
TMR T21 D500
```

### Rung 58 — home: float calls

`T20`

- → SET M113

```
LD T20
SET M113
```

### Rung 59 — home: float satisfied

`T21`

- → RST M113

```
LD T21
RST M113
```

### Rung 60 — home: count refill minutes

`M113 AND NOT M110 AND ↑M8014`

- → INC D121

```
LD M113
ANI M110
ANDP M8014
INC D121
```

### Rung 61 — home: refill count reset

`NOT M113`

- → MOV K0 D121

```
LDI M113
MOV K0 D121
```

### Rung 62 — home: request after refill delay, or at once if the pump already runs

`M113 AND ([D121 >= D514] OR M153)`

- → SET M110

```
LD M113
LD>= D121 D514
OR M153
ANB
SET M110
```

### Rung 63 — home: count overrun minutes

`NOT M113 AND M110 AND ↑M8014`

- → INC D124

```
LDI M113
AND M110
ANDP M8014
INC D124
```

### Rung 64 — home: overrun count reset

`M113`

- → MOV K0 D124

```
LD M113
MOV K0 D124
```

### Rung 65 — home: request ends after overrun

`NOT M113 AND [D124 >= D516]`

- → RST M110

```
LDI M113
AND>= D124 D516
RST M110
```

### Rung 66 — irr: pipe flow must appear

`[D100 = K2] AND [D520 = K1] AND NOT X21`

- → TMR T13 D503

```
LD= D100 K2
AND= D520 K1
ANI X21
TMR T13 D503
```

### Rung 67 — irr: pipe flow lost while pump delivers

`[D100 = K3] AND [D520 = K1] AND NOT X21 AND X24`

- → TMR T14 D504

```
LD= D100 K3
AND= D520 K1
ANI X21
AND X24
TMR T14 D504
```

### Rung 68 — fault 7: Irrigation pipe no flow

`(T13 AND M157) OR T14`

- → SET M207

```
LD T13
AND M157
OR T14
SET M207
```

### Rung 69 — fault 7: condition still present

`T13 OR T14`

- → OUT M247

```
LD T13
OR T14
OUT M247
```

### Rung 70 — fault 7: cleared by reset

`M20 AND NOT M247`

- → RST M207

```
LD M20
ANI M247
RST M207
```

### Rung 71 — irr: count fill minutes

`[D100 = K3] AND ↑M8014`

- → INC D126

```
LD= D100 K3
ANDP M8014
INC D126
```

### Rung 72 — irr: fill minutes reset

`[D100 <> K3]`

- → MOV K0 D126

```
LD<> D100 K3
MOV K0 D126
```

### Rung 73 — fault 9: Irrigation fill timeout

`[D100 = K3] AND [D126 >= D517]`

- → SET M209

```
LD= D100 K3
AND>= D126 D517
SET M209
```

### Rung 74 — fault 9: condition still present

`NOT M8000`

- → OUT M249

```
LDI M8000
OUT M249
```

### Rung 75 — fault 9: cleared by reset

`M20 AND NOT M249`

- → RST M209

```
LD M20
ANI M249
RST M209
```

### Rung 76 — irr: zone fault latched

`M207 OR M209`

- → OUT M107

```
LD M207
OR M209
OUT M107
```

### Rung 77 — irr: request allowed now

`M100 AND M0 AND NOT M4 AND NOT M141 AND NOT M107 AND NOT M140`

- → OUT M104

```
LD M100
AND M0
ANI M4
ANI M141
ANI M107
ANI M140
OUT M104
```

### Rung 78 — irr: flow proof

`([D520 = K1] AND X21) OR ([D520 = K0] AND X24)`

- → OUT M102

```
LD= D520 K1
AND X21
LD= D520 K0
AND X24
ORB
OUT M102
```

### Rung 79 — irr: IDLE -> OPENING

`[D100 = K0] AND M104`

- → MOV K1 D100

```
LD= D100 K0
AND M104
MOV K1 D100
```

### Rung 80 — irr: OPENING -> PROVING (valve open, pump running)

`[D100 = K1] AND M101 AND M154`

- → MOV K2 D100

```
LD= D100 K1
AND M101
AND M154
MOV K2 D100
```

### Rung 81 — irr: PROVING -> FILLING

`[D100 = K2] AND M102`

- → MOV K3 D100

```
LD= D100 K2
AND M102
MOV K3 D100
```

### Rung 82 — irr: request gone -> CLOSING

`([D100 = K1] OR [D100 = K2] OR [D100 = K3]) AND NOT M104`

- → MOV K4 D100

```
LD= D100 K1
OR= D100 K2
OR= D100 K3
ANI M104
MOV K4 D100
```

### Rung 83 — irr: request back while closing

`[D100 = K4] AND M104`

- → MOV K1 D100

```
LD= D100 K4
AND M104
MOV K1 D100
```

### Rung 84 — irr: another valve stays open, or pump stopped for the close delay and the contactor really open (or welded fault holds the pool valve open)

`M115 OR M125 OR (NOT M153 AND M152 AND (NOT X23 OR M204))`

- → OUT M106

```
LD M115
OR M125
LDI M153
AND M152
LDI X23
OR M204
ANB
ORB
OUT M106
```

### Rung 85 — irr: CLOSING -> IDLE

`[D100 = K4] AND M106 AND NOT M107`

- → MOV K0 D100

```
LD= D100 K4
AND M106
ANI M107
MOV K0 D100
```

### Rung 86 — irr: CLOSING -> FAULT

`[D100 = K4] AND M106 AND M107`

- → MOV K9 D100

```
LD= D100 K4
AND M106
AND M107
MOV K9 D100
```

### Rung 87 — irr: fault cleared by reset -> IDLE

`[D100 = K9] AND NOT M107`

- → MOV K0 D100

```
LD= D100 K9
ANI M107
MOV K0 D100
```

### Rung 88 — irr: valve command

`[D100 = K1] OR [D100 = K2] OR [D100 = K3] OR [D100 = K4]`

- → OUT M11

```
LD= D100 K1
OR= D100 K2
OR= D100 K3
OR= D100 K4
OUT M11
```

### Rung 89 — irr: valve-open delay

`M11`

- → TMR T12 D501

```
LD M11
TMR T12 D501
```

### Rung 90 — irr: valve established

`T12`

- → OUT M101

```
LD T12
OUT M101
```

### Rung 91 — irr: valve established and staying open

`M101 AND ([D100 = K1] OR [D100 = K2] OR [D100 = K3])`

- → OUT M105

```
LD M101
LD= D100 K1
OR= D100 K2
OR= D100 K3
ANB
OUT M105
```

### Rung 92 — home: pipe flow must appear

`[D101 = K2] AND M8000 AND NOT X4`

- → TMR T23 D503

```
LD= D101 K2
AND M8000
ANI X4
TMR T23 D503
```

### Rung 93 — home: pipe flow lost while pump delivers

`[D101 = K3] AND M8000 AND NOT X4 AND X24`

- → TMR T24 D504

```
LD= D101 K3
AND M8000
ANI X4
AND X24
TMR T24 D504
```

### Rung 94 — fault 8: Home pipe no flow

`(T23 AND M157) OR T24`

- → SET M208

```
LD T23
AND M157
OR T24
SET M208
```

### Rung 95 — fault 8: condition still present

`T23 OR T24`

- → OUT M248

```
LD T23
OR T24
OUT M248
```

### Rung 96 — fault 8: cleared by reset

`M20 AND NOT M248`

- → RST M208

```
LD M20
ANI M248
RST M208
```

### Rung 97 — home: count fill minutes

`[D101 = K3] AND ↑M8014`

- → INC D127

```
LD= D101 K3
ANDP M8014
INC D127
```

### Rung 98 — home: fill minutes reset

`[D101 <> K3]`

- → MOV K0 D127

```
LD<> D101 K3
MOV K0 D127
```

### Rung 99 — fault 10: Home fill timeout

`[D101 = K3] AND [D127 >= D518]`

- → SET M210

```
LD= D101 K3
AND>= D127 D518
SET M210
```

### Rung 100 — fault 10: condition still present

`NOT M8000`

- → OUT M250

```
LDI M8000
OUT M250
```

### Rung 101 — fault 10: cleared by reset

`M20 AND NOT M250`

- → RST M210

```
LD M20
ANI M250
RST M210
```

### Rung 102 — home: zone fault latched

`M208 OR M210`

- → OUT M117

```
LD M208
OR M210
OUT M117
```

### Rung 103 — home: request allowed now

`M110 AND M0 AND NOT M4 AND NOT M141 AND NOT M117 AND NOT M140`

- → OUT M114

```
LD M110
AND M0
ANI M4
ANI M141
ANI M117
ANI M140
OUT M114
```

### Rung 104 — home: flow proof

`X4`

- → OUT M112

```
LD X4
OUT M112
```

### Rung 105 — home: IDLE -> OPENING

`[D101 = K0] AND M114`

- → MOV K1 D101

```
LD= D101 K0
AND M114
MOV K1 D101
```

### Rung 106 — home: OPENING -> PROVING (valve open, pump running)

`[D101 = K1] AND M111 AND M154`

- → MOV K2 D101

```
LD= D101 K1
AND M111
AND M154
MOV K2 D101
```

### Rung 107 — home: PROVING -> FILLING

`[D101 = K2] AND M112`

- → MOV K3 D101

```
LD= D101 K2
AND M112
MOV K3 D101
```

### Rung 108 — home: request gone -> CLOSING

`([D101 = K1] OR [D101 = K2] OR [D101 = K3]) AND NOT M114`

- → MOV K4 D101

```
LD= D101 K1
OR= D101 K2
OR= D101 K3
ANI M114
MOV K4 D101
```

### Rung 109 — home: request back while closing

`[D101 = K4] AND M114`

- → MOV K1 D101

```
LD= D101 K4
AND M114
MOV K1 D101
```

### Rung 110 — home: another valve stays open, or pump stopped for the close delay and the contactor really open (or welded fault holds the pool valve open)

`M105 OR M125 OR (NOT M153 AND M152 AND (NOT X23 OR M204))`

- → OUT M116

```
LD M105
OR M125
LDI M153
AND M152
LDI X23
OR M204
ANB
ORB
OUT M116
```

### Rung 111 — home: CLOSING -> IDLE

`[D101 = K4] AND M116 AND NOT M117`

- → MOV K0 D101

```
LD= D101 K4
AND M116
ANI M117
MOV K0 D101
```

### Rung 112 — home: CLOSING -> FAULT

`[D101 = K4] AND M116 AND M117`

- → MOV K9 D101

```
LD= D101 K4
AND M116
AND M117
MOV K9 D101
```

### Rung 113 — home: fault cleared by reset -> IDLE

`[D101 = K9] AND NOT M117`

- → MOV K0 D101

```
LD= D101 K9
ANI M117
MOV K0 D101
```

### Rung 114 — home: valve command

`[D101 = K1] OR [D101 = K2] OR [D101 = K3] OR [D101 = K4]`

- → OUT M12

```
LD= D101 K1
OR= D101 K2
OR= D101 K3
OR= D101 K4
OUT M12
```

### Rung 115 — home: valve-open delay

`M12`

- → TMR T22 D501

```
LD M12
TMR T22 D501
```

### Rung 116 — home: valve established

`T22`

- → OUT M111

```
LD T22
OUT M111
```

### Rung 117 — home: valve established and staying open

`M111 AND ([D101 = K1] OR [D101 = K2] OR [D101 = K3])`

- → OUT M115

```
LD M111
LD= D101 K1
OR= D101 K2
OR= D101 K3
ANB
OUT M115
```

### Rung 118 — pool: pipe flow must appear

`[D102 = K2] AND [D521 = K1] AND NOT X25`

- → TMR T33 D503

```
LD= D102 K2
AND= D521 K1
ANI X25
TMR T33 D503
```

### Rung 119 — pool: pipe flow lost while pump delivers

`[D102 = K3] AND [D521 = K1] AND NOT X25 AND X24`

- → TMR T34 D504

```
LD= D102 K3
AND= D521 K1
ANI X25
AND X24
TMR T34 D504
```

### Rung 120 — fault 11: Pool pipe no flow

`(T33 AND M157) OR T34`

- → SET M211

```
LD T33
AND M157
OR T34
SET M211
```

### Rung 121 — fault 11: condition still present

`T33 OR T34`

- → OUT M251

```
LD T33
OR T34
OUT M251
```

### Rung 122 — fault 11: cleared by reset

`M20 AND NOT M251`

- → RST M211

```
LD M20
ANI M251
RST M211
```

### Rung 123 — pool: zone fault latched

`M211`

- → OUT M127

```
LD M211
OUT M127
```

### Rung 124 — pool: request allowed now

`M120 AND M0 AND NOT M4 AND NOT M141 AND NOT M127`

- → OUT M124

```
LD M120
AND M0
ANI M4
ANI M141
ANI M127
OUT M124
```

### Rung 125 — pool: flow proof

`([D521 = K1] AND X25) OR ([D521 = K0] AND X24)`

- → OUT M122

```
LD= D521 K1
AND X25
LD= D521 K0
AND X24
ORB
OUT M122
```

### Rung 126 — pool: IDLE -> OPENING

`[D102 = K0] AND M124`

- → MOV K1 D102

```
LD= D102 K0
AND M124
MOV K1 D102
```

### Rung 127 — pool: OPENING -> PROVING (valve open, pump running)

`[D102 = K1] AND M121 AND M154`

- → MOV K2 D102

```
LD= D102 K1
AND M121
AND M154
MOV K2 D102
```

### Rung 128 — pool: PROVING -> FILLING

`[D102 = K2] AND M122`

- → MOV K3 D102

```
LD= D102 K2
AND M122
MOV K3 D102
```

### Rung 129 — pool: request gone -> CLOSING

`([D102 = K1] OR [D102 = K2] OR [D102 = K3]) AND NOT M124`

- → MOV K4 D102

```
LD= D102 K1
OR= D102 K2
OR= D102 K3
ANI M124
MOV K4 D102
```

### Rung 130 — pool: request back while closing

`[D102 = K4] AND M124`

- → MOV K1 D102

```
LD= D102 K4
AND M124
MOV K1 D102
```

### Rung 131 — pool: another valve stays open, or pump stopped for the close delay and the contactor really open (or welded fault holds the pool valve open)

`M105 OR M115 OR (NOT M153 AND M152 AND (NOT X23 OR M204))`

- → OUT M126

```
LD M105
OR M115
LDI M153
AND M152
LDI X23
OR M204
ANB
ORB
OUT M126
```

### Rung 132 — pool: CLOSING -> IDLE

`[D102 = K4] AND M126 AND NOT M127`

- → MOV K0 D102

```
LD= D102 K4
AND M126
ANI M127
MOV K0 D102
```

### Rung 133 — pool: CLOSING -> FAULT

`[D102 = K4] AND M126 AND M127`

- → MOV K9 D102

```
LD= D102 K4
AND M126
AND M127
MOV K9 D102
```

### Rung 134 — pool: fault cleared by reset -> IDLE

`[D102 = K9] AND NOT M127`

- → MOV K0 D102

```
LD= D102 K9
ANI M127
MOV K0 D102
```

### Rung 135 — pool: valve command

`[D102 = K1] OR [D102 = K2] OR [D102 = K3] OR [D102 = K4]`

- → OUT M13

```
LD= D102 K1
OR= D102 K2
OR= D102 K3
OR= D102 K4
OUT M13
```

### Rung 136 — pool: valve-open delay

`M13`

- → TMR T32 D501

```
LD M13
TMR T32 D501
```

### Rung 137 — pool: valve established

`T32`

- → OUT M121

```
LD T32
OUT M121
```

### Rung 138 — pool: valve established and staying open

`M121 AND ([D102 = K1] OR [D102 = K2] OR [D102 = K3])`

- → OUT M125

```
LD M121
LD= D102 K1
OR= D102 K2
OR= D102 K3
ANB
OUT M125
```

### Rung 139 — contactor should have closed

`M10 AND NOT X23 AND X3 AND NOT X22`

- → TMR T42 D505

```
LD M10
ANI X23
AND X3
ANI X22
TMR T42 D505
```

### Rung 140 — fault 3: Contactor did not close

`T42`

- → SET M203

```
LD T42
SET M203
```

### Rung 141 — fault 3: condition still present

`T42`

- → OUT M243

```
LD T42
OUT M243
```

### Rung 142 — fault 3: cleared by reset

`M20 AND NOT M243`

- → RST M203

```
LD M20
ANI M243
RST M203
```

### Rung 143 — contactor closed with coil off (not in MANUAL)

`(M0 OR M2) AND NOT M10 AND X23`

- → TMR T43 D506

```
LD M0
OR M2
ANI M10
AND X23
TMR T43 D506
```

### Rung 144 — fault 4: Contactor welded

`T43`

- → SET M204

```
LD T43
SET M204
```

### Rung 145 — fault 4: condition still present

`T43`

- → OUT M244

```
LD T43
OUT M244
```

### Rung 146 — fault 4: cleared by reset

`M20 AND NOT M244`

- → RST M204

```
LD M20
ANI M244
RST M204
```

### Rung 147 — faults that block the pump (codes 1–6)

`M201 OR M202 OR M203 OR M204 OR M205 OR M206`

- → OUT M24

```
LD M201
OR M202
OR M203
OR M204
OR M205
OR M206
OUT M24
```

### Rung 148 — pump needed: a zone proving/filling, or opening with its valve established

`([D100 = K2] OR [D100 = K3]) OR ([D100 = K1] AND (M101 OR M153)) OR ([D101 = K2] OR [D101 = K3]) OR ([D101 = K1] AND (M111 OR M153)) OR ([D102 = K2] OR [D102 = K3]) OR ([D102 = K1] AND (M121 OR M153))`

- → OUT M150

```
LD= D100 K2
OR= D100 K3
LD= D100 K1
LD M101
OR M153
ANB
ORB
LD= D101 K2
OR= D101 K3
ORB
LD= D101 K1
LD M111
OR M153
ANB
ORB
LD= D102 K2
OR= D102 K3
ORB
LD= D102 K1
LD M121
OR M153
ANB
ORB
OUT M150
```

### Rung 149 — power-up: no recent starts

`M8002`

- → MOV K60 D130
- → MOV K60 D131
- → MOV K60 D132
- → MOV K60 D133
- → MOV K60 D134
- → MOV K60 D135
- → MOV K60 D136
- → MOV K60 D137
- → MOV K60 D138
- → MOV K60 D139

```
LD M8002
MOV K60 D130
MOV K60 D131
MOV K60 D132
MOV K60 D133
MOV K60 D134
MOV K60 D135
MOV K60 D136
MOV K60 D137
MOV K60 D138
MOV K60 D139
```

### Rung 150 — age start #1

`↑M8014 AND [D130 < K60]`

- → INC D130

```
LDP M8014
AND< D130 K60
INC D130
```

### Rung 151 — age start #2

`↑M8014 AND [D131 < K60]`

- → INC D131

```
LDP M8014
AND< D131 K60
INC D131
```

### Rung 152 — age start #3

`↑M8014 AND [D132 < K60]`

- → INC D132

```
LDP M8014
AND< D132 K60
INC D132
```

### Rung 153 — age start #4

`↑M8014 AND [D133 < K60]`

- → INC D133

```
LDP M8014
AND< D133 K60
INC D133
```

### Rung 154 — age start #5

`↑M8014 AND [D134 < K60]`

- → INC D134

```
LDP M8014
AND< D134 K60
INC D134
```

### Rung 155 — age start #6

`↑M8014 AND [D135 < K60]`

- → INC D135

```
LDP M8014
AND< D135 K60
INC D135
```

### Rung 156 — age start #7

`↑M8014 AND [D136 < K60]`

- → INC D136

```
LDP M8014
AND< D136 K60
INC D136
```

### Rung 157 — age start #8

`↑M8014 AND [D137 < K60]`

- → INC D137

```
LDP M8014
AND< D137 K60
INC D137
```

### Rung 158 — age start #9

`↑M8014 AND [D138 < K60]`

- → INC D138

```
LDP M8014
AND< D138 K60
INC D138
```

### Rung 159 — age start #10

`↑M8014 AND [D139 < K60]`

- → INC D139

```
LDP M8014
AND< D139 K60
INC D139
```

### Rung 160 — count starts in the last hour

`M8000`

- → MOV K0 D140

```
LD M8000
MOV K0 D140
```

### Rung 161 — start #1 within the hour

`[D130 < K60]`

- → INC D140

```
LD< D130 K60
INC D140
```

### Rung 162 — start #2 within the hour

`[D131 < K60]`

- → INC D140

```
LD< D131 K60
INC D140
```

### Rung 163 — start #3 within the hour

`[D132 < K60]`

- → INC D140

```
LD< D132 K60
INC D140
```

### Rung 164 — start #4 within the hour

`[D133 < K60]`

- → INC D140

```
LD< D133 K60
INC D140
```

### Rung 165 — start #5 within the hour

`[D134 < K60]`

- → INC D140

```
LD< D134 K60
INC D140
```

### Rung 166 — start #6 within the hour

`[D135 < K60]`

- → INC D140

```
LD< D135 K60
INC D140
```

### Rung 167 — start #7 within the hour

`[D136 < K60]`

- → INC D140

```
LD< D136 K60
INC D140
```

### Rung 168 — start #8 within the hour

`[D137 < K60]`

- → INC D140

```
LD< D137 K60
INC D140
```

### Rung 169 — start #9 within the hour

`[D138 < K60]`

- → INC D140

```
LD< D138 K60
INC D140
```

### Rung 170 — start #10 within the hour

`[D139 < K60]`

- → INC D140

```
LD< D139 K60
INC D140
```

### Rung 171 — starts per hour below the limit

`[D140 < D509]`

- → OUT M159

```
LD< D140 D509
OUT M159
```

### Rung 172 — minimum off timer

`NOT M10`

- → TMR T41 D508

```
LDI M10
TMR T41 D508
```

### Rung 173 — minimum off time satisfied

`T41 OR NOT M156`

- → OUT M155

```
LD T41
ORI M156
OUT M155
```

### Rung 174 — start permitted

`M0 AND M5 AND NOT M24 AND NOT M4 AND M155 AND M159`

- → OUT M151

```
LD M0
AND M5
ANI M24
ANI M4
AND M155
AND M159
OUT M151
```

### Rung 175 — pump OFF -> STARTING (record the start)

`[D103 = K0] AND M150 AND M151`

- → MOV D138 D139
- → MOV D137 D138
- → MOV D136 D137
- → MOV D135 D136
- → MOV D134 D135
- → MOV D133 D134
- → MOV D132 D133
- → MOV D131 D132
- → MOV D130 D131
- → MOV K0 D130
- → SET M156
- → MOV K1 D103

```
LD= D103 K0
AND M150
AND M151
MOV D138 D139
MOV D137 D138
MOV D136 D137
MOV D135 D136
MOV D134 D135
MOV D133 D134
MOV D132 D133
MOV D131 D132
MOV D130 D131
MOV K0 D130
SET M156
MOV K1 D103
```

### Rung 176 — pump STARTING -> RUNNING

`[D103 = K1] AND X23`

- → MOV K2 D103

```
LD= D103 K1
AND X23
MOV K2 D103
```

### Rung 177 — pump stop: no request or not AUTO

`([D103 = K1] OR [D103 = K2]) AND (NOT M150 OR NOT M0)`

- → MOV K0 D103

```
LD= D103 K1
OR= D103 K2
LDI M150
ORI M0
ANB
MOV K0 D103
```

### Rung 178 — blocking fault -> LOCKOUT

`M24 AND [D103 <> K9]`

- → MOV K9 D103

```
LD M24
AND<> D103 K9
MOV K9 D103
```

### Rung 179 — LOCKOUT cleared by reset -> OFF

`[D103 = K9] AND NOT M24`

- → MOV K0 D103

```
LD= D103 K9
ANI M24
MOV K0 D103
```

### Rung 180 — pump flow proven

`[D103 = K2] AND X24`

- → SET M157

```
LD= D103 K2
AND X24
SET M157
```

### Rung 181 — flow proof resets when not running

`[D103 <> K2]`

- → RST M157

```
LD<> D103 K2
RST M157
```

### Rung 182 — pump flow must appear

`[D103 = K2] AND NOT M157`

- → TMR T44 D503

```
LD= D103 K2
ANI M157
TMR T44 D503
```

### Rung 183 — pump flow lost

`[D103 = K2] AND M157 AND NOT X24`

- → TMR T45 D504

```
LD= D103 K2
AND M157
ANI X24
TMR T45 D504
```

### Rung 184 — dry well: stop and wait

`T44 OR T45`

- → OUT M158
- → INC D111
- → MOV K3 D103

```
LD T44
OR T45
OUT M158
INC D111
MOV K3 D103
```

### Rung 185 — fault 6: Dry well, lockout after retries

`M158 AND [D111 >= D511]`

- → SET M206

```
LD M158
AND>= D111 D511
SET M206
```

### Rung 186 — fault 6: condition still present

`NOT M8000`

- → OUT M246

```
LDI M8000
OUT M246
```

### Rung 187 — fault 6: cleared by reset

`M20 AND NOT M246`

- → RST M206

```
LD M20
ANI M246
RST M206
```

### Rung 188 — dry well: too many retries -> LOCKOUT

`M158 AND [D111 >= D511]`

- → MOV K9 D103

```
LD M158
AND>= D111 D511
MOV K9 D103
```

### Rung 189 — dry-well retry delay

`[D103 = K3]`

- → TMR T46 D510

```
LD= D103 K3
TMR T46 D510
```

### Rung 190 — dry well: retry allowed

`[D103 = K3] AND T46`

- → MOV K0 D103

```
LD= D103 K3
AND T46
MOV K0 D103
```

### Rung 191 — info 20

`[D103 = K3]`

- → OUT M220

```
LD= D103 K3
OUT M220
```

### Rung 192 — good-run timer

`[D103 = K2] AND X24`

- → TMR T47 D512

```
LD= D103 K2
AND X24
TMR T47 D512
```

### Rung 193 — good run or reset: clear dry-well count

`T47 OR M20`

- → MOV K0 D111

```
LD T47
OR M20
MOV K0 D111
```

### Rung 194 — pump command

`[D103 = K1] OR [D103 = K2]`

- → OUT M153
- → OUT M10

```
LD= D103 K1
OR= D103 K2
OUT M153
OUT M10
```

### Rung 195 — pump running

`[D103 = K2]`

- → OUT M154

```
LD= D103 K2
OUT M154
```

### Rung 196 — pump unavailable: zones close and wait

`([D103 = K3] OR [D103 = K9]) OR M24`

- → OUT M141

```
LD= D103 K3
OR= D103 K9
OR M24
OUT M141
```

### Rung 197 — pump-off timer

`NOT M10`

- → TMR T40 D502

```
LDI M10
TMR T40 D502
```

### Rung 198 — pump off for the valve-close delay

`T40`

- → OUT M152

```
LD T40
OUT M152
```

### Rung 199 — hard stop: every state to 0

`M4`

- → MOV K0 D100
- → MOV K0 D101
- → MOV K0 D102
- → MOV K0 D103

```
LD M4
MOV K0 D100
MOV K0 D101
MOV K0 D102
MOV K0 D103
```

### Rung 200 — reset: silence and acknowledge

`M20`

- → RST M22
- → RST M21

```
LD M20
RST M22
RST M21
```

### Rung 201 — new fault 1: alarm

`↑M201`

- → SET M22
- → SET M21

```
LDP M201
SET M22
SET M21
```

### Rung 202 — new fault 2: alarm

`↑M202`

- → SET M22
- → SET M21

```
LDP M202
SET M22
SET M21
```

### Rung 203 — new fault 3: alarm

`↑M203`

- → SET M22
- → SET M21

```
LDP M203
SET M22
SET M21
```

### Rung 204 — new fault 4: alarm

`↑M204`

- → SET M22
- → SET M21

```
LDP M204
SET M22
SET M21
```

### Rung 205 — new fault 5: alarm

`↑M205`

- → SET M22
- → SET M21

```
LDP M205
SET M22
SET M21
```

### Rung 206 — new fault 6: alarm

`↑M206`

- → SET M22
- → SET M21

```
LDP M206
SET M22
SET M21
```

### Rung 207 — new fault 7: alarm

`↑M207`

- → SET M22
- → SET M21

```
LDP M207
SET M22
SET M21
```

### Rung 208 — new fault 8: alarm

`↑M208`

- → SET M22
- → SET M21

```
LDP M208
SET M22
SET M21
```

### Rung 209 — new fault 9: alarm

`↑M209`

- → SET M22
- → SET M21

```
LDP M209
SET M22
SET M21
```

### Rung 210 — new fault 10: alarm

`↑M210`

- → SET M22
- → SET M21

```
LDP M210
SET M22
SET M21
```

### Rung 211 — new fault 11: alarm

`↑M211`

- → SET M22
- → SET M21

```
LDP M211
SET M22
SET M21
```

### Rung 212 — any fault

`M201 OR M202 OR M203 OR M204 OR M205 OR M206 OR M207 OR M208 OR M209 OR M210 OR M211`

- → OUT M23

```
LD M201
OR M202
OR M203
OR M204
OR M205
OR M206
OR M207
OR M208
OR M209
OR M210
OR M211
OUT M23
```

### Rung 213 — fault code: none

`M8000`

- → MOV K0 D110

```
LD M8000
MOV K0 D110
```

### Rung 214 — fault code: info 20

`M220`

- → MOV K20 D110

```
LD M220
MOV K20 D110
```

### Rung 215 — fault code 11 (lower codes overwrite)

`M211`

- → MOV K11 D110

```
LD M211
MOV K11 D110
```

### Rung 216 — fault code 10 (lower codes overwrite)

`M210`

- → MOV K10 D110

```
LD M210
MOV K10 D110
```

### Rung 217 — fault code 9 (lower codes overwrite)

`M209`

- → MOV K9 D110

```
LD M209
MOV K9 D110
```

### Rung 218 — fault code 8 (lower codes overwrite)

`M208`

- → MOV K8 D110

```
LD M208
MOV K8 D110
```

### Rung 219 — fault code 7 (lower codes overwrite)

`M207`

- → MOV K7 D110

```
LD M207
MOV K7 D110
```

### Rung 220 — fault code 6 (lower codes overwrite)

`M206`

- → MOV K6 D110

```
LD M206
MOV K6 D110
```

### Rung 221 — fault code 5 (lower codes overwrite)

`M205`

- → MOV K5 D110

```
LD M205
MOV K5 D110
```

### Rung 222 — fault code 4 (lower codes overwrite)

`M204`

- → MOV K4 D110

```
LD M204
MOV K4 D110
```

### Rung 223 — fault code 3 (lower codes overwrite)

`M203`

- → MOV K3 D110

```
LD M203
MOV K3 D110
```

### Rung 224 — fault code 2 (lower codes overwrite)

`M202`

- → MOV K2 D110

```
LD M202
MOV K2 D110
```

### Rung 225 — fault code 1 (lower codes overwrite)

`M201`

- → MOV K1 D110

```
LD M201
MOV K1 D110
```

### Rung 226 — slow blink timer, 4 s period

`NOT T1`

- → TMR T1 K40

```
LDI T1
TMR T1 K40
```

### Rung 227 — fault light: fast flash unacked, steady acked, slow blink info 20

`(M23 AND M21 AND M8013) OR (M23 AND NOT M21) OR (NOT M23 AND M220 AND [T1 < K20])`

- → OUT M25

```
LD M23
AND M21
AND M8013
LD M23
ANI M21
ORB
LDI M23
AND M220
AND< T1 K20
ORB
OUT M25
```

### Rung 228 — output: contactor

`M10 AND NOT M4`

- → OUT Y0

```
LD M10
ANI M4
OUT Y0
```

### Rung 229 — output: irrigation valve

`M11 AND NOT M4`

- → OUT Y1

```
LD M11
ANI M4
OUT Y1
```

### Rung 230 — output: home valve

`M12 AND NOT M4`

- → OUT Y2

```
LD M12
ANI M4
OUT Y2
```

### Rung 231 — output: pool valve (also forced open by a welded contactor)

`(M13 AND NOT M4) OR (M204 AND NOT M1)`

- → OUT Y3

```
LD M13
ANI M4
LD M204
ANI M1
ORB
OUT Y3
```

### Rung 232 — output: buzzer

`M22`

- → OUT Y4

```
LD M22
OUT Y4
```

### Rung 233 — output: fault light

`M25`

- → OUT Y5

```
LD M25
OUT Y5
```

