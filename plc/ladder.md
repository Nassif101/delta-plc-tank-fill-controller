# Tank fill controller — ladder listing

Generated file: do not edit. Each rung shows the ladder drawing, the condition as text
(↑ = rising edge, ↓ = falling edge, [a op b] = compare contact), its outputs, and the
same rung as instruction list.

Legend: `-| |-` normally open contact, `-|/|-` normally closed, `-|P|-` rising edge,
`-|F|-` falling edge, `-[= D103 K1]-` compare contact, `-( )-` coil, `-(S)-` set,
`-(R)-` reset, `-[TMR ...]-` / `-[MOV ...]-` instructions. The address is above each
element and its name below. Parallel branches join at `+`.

### Rung 1 — first power-up: load parameter defaults

```text
|    M8002                                                     D500        |
|-----| |-------[<> D549 K12345]-------------+------------[MOV K30 D500]---|
|  FIRST_SCAN   PARAM_INIT_MARK              |            FLOAT_DEBOUNCE   |
|                                            |                 D501        |
|                                            +------------[MOV K50 D501]---|
|                                            |           VALVE_OPEN_DELAY  |
|                                            |                D502         |
|                                            +-----------[MOV K30 D502]----|
|                                            |          VALVE_CLOSE_DELAY  |
|                                            |                D503         |
|                                            +-----------[MOV K250 D503]---|
|                                            |             FLOW_PROVE      |
|                                            |                 D504        |
|                                            +------------[MOV K50 D504]---|
|                                            |              FLOW_LOSS      |
|                                            |                D505         |
|                                            +-----------[MOV K10 D505]----|
|                                            |         CONTACTOR_FEEDBACK  |
|                                            |                 D506        |
|                                            +------------[MOV K20 D506]---|
|                                            |             WELDED_CHECK    |
|                                            |                D507         |
|                                            +-----------[MOV K600 D507]---|
|                                            |            MAINS_STABLE     |
|                                            |                D508         |
|                                            +----------[MOV K1800 D508]---|
|                                            |              MIN_OFF        |
|                                            |               D509          |
|                                            +-----------[MOV K6 D509]-----|
|                                            |        MAX_STARTS_PER_HOUR  |
|                                            |               D510          |
|                                            +---------[MOV K18000 D510]---|
|                                            |          DRY_RETRY_DELAY    |
|                                            |                 D511        |
|                                            +-------------[MOV K3 D511]---|
|                                            |            DRY_MAX_RETRIES  |
|                                            |                D512         |
|                                            +----------[MOV K3000 D512]---|
|                                            |              GOOD_RUN       |
|                                            |                 D513        |
|                                            +------------[MOV K15 D513]---|
|                                            |           REFILL_DELAY_IRR  |
|                                            |                D514         |
|                                            +-----------[MOV K15 D514]----|
|                                            |          REFILL_DELAY_HOME  |
|                                            |                 D515        |
|                                            +-------------[MOV K0 D515]---|
|                                            |              OVERRUN_IRR    |
|                                            |                 D516        |
|                                            +-------------[MOV K0 D516]---|
|                                            |             OVERRUN_HOME    |
|                                            |                D517         |
|                                            +-----------[MOV K180 D517]---|
|                                            |          FILL_TIMEOUT_IRR   |
|                                            |                D518         |
|                                            +-----------[MOV K120 D518]---|
|                                            |          FILL_TIMEOUT_HOME  |
|                                            |                 D519        |
|                                            +------------[MOV K30 D519]---|
|                                            |             POOL_MAX_RUN    |
|                                            |            D520             |
|                                            +--------[MOV K1 D520]--------|
|                                            |  IRR_FLOW_SWITCH_INSTALLED  |
|                                            |            D521             |
|                                            +-------[MOV K0 D521]---------|
|                                            | POOL_FLOW_SWITCH_INSTALLED  |
|                                            |            D522             |
|                                            +-------[MOV K0 D522]---------|
|                                            | PUMP_FLOW_SWITCH_INSTALLED  |
|                                            |                 D523        |
|                                            +------------[MOV K10 D523]---|
|                                            |            SURGE_GAP_TIME   |
|                                            |                 D524        |
|                                            +-------------[MOV K5 D524]---|
|                                            |            SURGE_MAX_GAPS   |
|                                            |                D525         |
|                                            +----------[MOV K1200 D525]---|
|                                            |            SURGE_WINDOW     |
|                                            |               D549          |
|                                            +---------[MOV K12345 D549]---|
|                                                       PARAM_INIT_MARK    |
```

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
- → MOV K30 D519
- → MOV K1 D520
- → MOV K0 D521
- → MOV K0 D522
- → MOV K10 D523
- → MOV K5 D524
- → MOV K1200 D525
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
MOV K30 D519
MOV K1 D520
MOV K0 D521
MOV K0 D522
MOV K10 D523
MOV K5 D524
MOV K1200 D525
MOV K12345 D549
```

### Rung 2 — float_debounce out of range 0..600: restore default

```text
|                                                              D500        |
|-+--[< D500 K0]----+-------------------------------------[MOV K30 D500]---|
| | FLOAT_DEBOUNCE  |                                     FLOAT_DEBOUNCE   |
| |                 |                                                      |
| +--[> D500 K600]--+                                                      |
|   FLOAT_DEBOUNCE                                                         |
```

`[D500 < K0] OR [D500 > K600]`

- → MOV K30 D500

```
LD< D500 K0
OR> D500 K600
MOV K30 D500
```

### Rung 3 — valve_open_delay out of range 10..600: restore default

```text
|                                                              D501        |
|-+---[< D501 K10]---+------------------------------------[MOV K50 D501]---|
| | VALVE_OPEN_DELAY |                                   VALVE_OPEN_DELAY  |
| |                  |                                                     |
| +--[> D501 K600]---+                                                     |
|   VALVE_OPEN_DELAY                                                       |
```

`[D501 < K10] OR [D501 > K600]`

- → MOV K50 D501

```
LD< D501 K10
OR> D501 K600
MOV K50 D501
```

### Rung 4 — valve_close_delay out of range 0..600: restore default

```text
|                                                             D502         |
|-+----[< D502 K0]----+----------------------------------[MOV K30 D502]----|
| | VALVE_CLOSE_DELAY |                                 VALVE_CLOSE_DELAY  |
| |                   |                                                    |
| +---[> D502 K600]---+                                                    |
|   VALVE_CLOSE_DELAY                                                      |
```

`[D502 < K0] OR [D502 > K600]`

- → MOV K30 D502

```
LD< D502 K0
OR> D502 K600
MOV K30 D502
```

### Rung 5 — flow_prove out of range 50..1800: restore default

```text
|                                                             D503         |
|-+--[< D503 K50]----+-----------------------------------[MOV K250 D503]---|
| |   FLOW_PROVE     |                                     FLOW_PROVE      |
| |                  |                                                     |
| +--[> D503 K1800]--+                                                     |
|      FLOW_PROVE                                                          |
```

`[D503 < K50] OR [D503 > K1800]`

- → MOV K250 D503

```
LD< D503 K50
OR> D503 K1800
MOV K250 D503
```

### Rung 6 — flow_loss out of range 10..600: restore default

```text
|                                                              D504        |
|-+--[< D504 K10]---+-------------------------------------[MOV K50 D504]---|
| |   FLOW_LOSS     |                                       FLOW_LOSS      |
| |                 |                                                      |
| +--[> D504 K600]--+                                                      |
|      FLOW_LOSS                                                           |
```

`[D504 < K10] OR [D504 > K600]`

- → MOV K50 D504

```
LD< D504 K10
OR> D504 K600
MOV K50 D504
```

### Rung 7 — contactor_feedback out of range 5..100: restore default

```text
|                                                             D505         |
|-+----[< D505 K5]-----+---------------------------------[MOV K10 D505]----|
| | CONTACTOR_FEEDBACK |                               CONTACTOR_FEEDBACK  |
| |                    |                                                   |
| +---[> D505 K100]----+                                                   |
|   CONTACTOR_FEEDBACK                                                     |
```

`[D505 < K5] OR [D505 > K100]`

- → MOV K10 D505

```
LD< D505 K5
OR> D505 K100
MOV K10 D505
```

### Rung 8 — welded_check out of range 5..100: restore default

```text
|                                                              D506        |
|-+--[< D506 K5]----+-------------------------------------[MOV K20 D506]---|
| | WELDED_CHECK    |                                      WELDED_CHECK    |
| |                 |                                                      |
| +--[> D506 K100]--+                                                      |
|    WELDED_CHECK                                                          |
```

`[D506 < K5] OR [D506 > K100]`

- → MOV K20 D506

```
LD< D506 K5
OR> D506 K100
MOV K20 D506
```

### Rung 9 — mains_stable out of range 0..6000: restore default

```text
|                                                             D507         |
|-+--[< D507 K0]-----+-----------------------------------[MOV K600 D507]---|
| | MAINS_STABLE     |                                    MAINS_STABLE     |
| |                  |                                                     |
| +--[> D507 K6000]--+                                                     |
|     MAINS_STABLE                                                         |
```

`[D507 < K0] OR [D507 > K6000]`

- → MOV K600 D507

```
LD< D507 K0
OR> D507 K6000
MOV K600 D507
```

### Rung 10 — min_off out of range 0..18000: restore default

```text
|                                                             D508         |
|-+--[< D508 K0]------+---------------------------------[MOV K1800 D508]---|
| |    MIN_OFF        |                                     MIN_OFF        |
| |                   |                                                    |
| +--[> D508 K18000]--+                                                    |
|        MIN_OFF                                                           |
```

`[D508 < K0] OR [D508 > K18000]`

- → MOV K1800 D508

```
LD< D508 K0
OR> D508 K18000
MOV K1800 D508
```

### Rung 11 — max_starts_per_hour out of range 1..10: restore default

```text
|                                                            D509          |
|-+-----[< D509 K1]-----+--------------------------------[MOV K6 D509]-----|
| | MAX_STARTS_PER_HOUR |                             MAX_STARTS_PER_HOUR  |
| |                     |                                                  |
| +----[> D509 K10]-----+                                                  |
|   MAX_STARTS_PER_HOUR                                                    |
```

`[D509 < K1] OR [D509 > K10]`

- → MOV K6 D509

```
LD< D509 K1
OR> D509 K10
MOV K6 D509
```

### Rung 12 — dry_retry_delay out of range 600..32000: restore default

```text
|                                                            D510          |
|-+--[< D510 K600]----+--------------------------------[MOV K18000 D510]---|
| | DRY_RETRY_DELAY   |                                 DRY_RETRY_DELAY    |
| |                   |                                                    |
| +--[> D510 K32000]--+                                                    |
|    DRY_RETRY_DELAY                                                       |
```

`[D510 < K600] OR [D510 > K32000]`

- → MOV K18000 D510

```
LD< D510 K600
OR> D510 K32000
MOV K18000 D510
```

### Rung 13 — dry_max_retries out of range 1..10: restore default

```text
|                                                              D511        |
|-+---[< D511 K1]---+--------------------------------------[MOV K3 D511]---|
| | DRY_MAX_RETRIES |                                     DRY_MAX_RETRIES  |
| |                 |                                                      |
| +--[> D511 K10]---+                                                      |
|   DRY_MAX_RETRIES                                                        |
```

`[D511 < K1] OR [D511 > K10]`

- → MOV K3 D511

```
LD< D511 K1
OR> D511 K10
MOV K3 D511
```

### Rung 14 — good_run out of range 100..32000: restore default

```text
|                                                             D512         |
|-+--[< D512 K100]----+---------------------------------[MOV K3000 D512]---|
| |    GOOD_RUN       |                                     GOOD_RUN       |
| |                   |                                                    |
| +--[> D512 K32000]--+                                                    |
|       GOOD_RUN                                                           |
```

`[D512 < K100] OR [D512 > K32000]`

- → MOV K3000 D512

```
LD< D512 K100
OR> D512 K32000
MOV K3000 D512
```

### Rung 15 — refill_delay_irr out of range 0..240: restore default

```text
|                                                              D513        |
|-+---[< D513 K0]----+------------------------------------[MOV K15 D513]---|
| | REFILL_DELAY_IRR |                                   REFILL_DELAY_IRR  |
| |                  |                                                     |
| +--[> D513 K240]---+                                                     |
|   REFILL_DELAY_IRR                                                       |
```

`[D513 < K0] OR [D513 > K240]`

- → MOV K15 D513

```
LD< D513 K0
OR> D513 K240
MOV K15 D513
```

### Rung 16 — refill_delay_home out of range 0..240: restore default

```text
|                                                             D514         |
|-+----[< D514 K0]----+----------------------------------[MOV K15 D514]----|
| | REFILL_DELAY_HOME |                                 REFILL_DELAY_HOME  |
| |                   |                                                    |
| +---[> D514 K240]---+                                                    |
|   REFILL_DELAY_HOME                                                      |
```

`[D514 < K0] OR [D514 > K240]`

- → MOV K15 D514

```
LD< D514 K0
OR> D514 K240
MOV K15 D514
```

### Rung 17 — overrun_irr out of range 0..60: restore default

```text
|                                                              D515        |
|-+--[< D515 K0]---+---------------------------------------[MOV K0 D515]---|
| |  OVERRUN_IRR   |                                        OVERRUN_IRR    |
| |                |                                                       |
| +--[> D515 K60]--+                                                       |
|    OVERRUN_IRR                                                           |
```

`[D515 < K0] OR [D515 > K60]`

- → MOV K0 D515

```
LD< D515 K0
OR> D515 K60
MOV K0 D515
```

### Rung 18 — overrun_home out of range 0..60: restore default

```text
|                                                              D516        |
|-+--[< D516 K0]---+---------------------------------------[MOV K0 D516]---|
| | OVERRUN_HOME   |                                       OVERRUN_HOME    |
| |                |                                                       |
| +--[> D516 K60]--+                                                       |
|    OVERRUN_HOME                                                          |
```

`[D516 < K0] OR [D516 > K60]`

- → MOV K0 D516

```
LD< D516 K0
OR> D516 K60
MOV K0 D516
```

### Rung 19 — fill_timeout_irr out of range 5..1440: restore default

```text
|                                                             D517         |
|-+---[< D517 K5]----+-----------------------------------[MOV K180 D517]---|
| | FILL_TIMEOUT_IRR |                                  FILL_TIMEOUT_IRR   |
| |                  |                                                     |
| +--[> D517 K1440]--+                                                     |
|   FILL_TIMEOUT_IRR                                                       |
```

`[D517 < K5] OR [D517 > K1440]`

- → MOV K180 D517

```
LD< D517 K5
OR> D517 K1440
MOV K180 D517
```

### Rung 20 — fill_timeout_home out of range 5..1440: restore default

```text
|                                                             D518         |
|-+----[< D518 K5]----+----------------------------------[MOV K120 D518]---|
| | FILL_TIMEOUT_HOME |                                 FILL_TIMEOUT_HOME  |
| |                   |                                                    |
| +--[> D518 K1440]---+                                                    |
|   FILL_TIMEOUT_HOME                                                      |
```

`[D518 < K5] OR [D518 > K1440]`

- → MOV K120 D518

```
LD< D518 K5
OR> D518 K1440
MOV K120 D518
```

### Rung 21 — pool_max_run out of range 5..1440: restore default

```text
|                                                              D519        |
|-+--[< D519 K5]-----+------------------------------------[MOV K30 D519]---|
| | POOL_MAX_RUN     |                                     POOL_MAX_RUN    |
| |                  |                                                     |
| +--[> D519 K1440]--+                                                     |
|     POOL_MAX_RUN                                                         |
```

`[D519 < K5] OR [D519 > K1440]`

- → MOV K30 D519

```
LD< D519 K5
OR> D519 K1440
MOV K30 D519
```

### Rung 22 — irr_flow_switch_installed out of range 0..1: restore default

```text
|                                                         D520             |
|-+--------[< D520 K0]--------+-----------------------[MOV K1 D520]--------|
| | IRR_FLOW_SWITCH_INSTALLED |                 IRR_FLOW_SWITCH_INSTALLED  |
| |                           |                                            |
| +--------[> D520 K1]--------+                                            |
|   IRR_FLOW_SWITCH_INSTALLED                                              |
```

`[D520 < K0] OR [D520 > K1]`

- → MOV K1 D520

```
LD< D520 K0
OR> D520 K1
MOV K1 D520
```

### Rung 23 — pool_flow_switch_installed out of range 0..1: restore default

```text
|                                                         D521             |
|-+--------[< D521 K0]---------+---------------------[MOV K0 D521]---------|
| | POOL_FLOW_SWITCH_INSTALLED |               POOL_FLOW_SWITCH_INSTALLED  |
| |                            |                                           |
| +--------[> D521 K1]---------+                                           |
|   POOL_FLOW_SWITCH_INSTALLED                                             |
```

`[D521 < K0] OR [D521 > K1]`

- → MOV K0 D521

```
LD< D521 K0
OR> D521 K1
MOV K0 D521
```

### Rung 24 — pump_flow_switch_installed out of range 0..1: restore default

```text
|                                                         D522             |
|-+--------[< D522 K0]---------+---------------------[MOV K0 D522]---------|
| | PUMP_FLOW_SWITCH_INSTALLED |               PUMP_FLOW_SWITCH_INSTALLED  |
| |                            |                                           |
| +--------[> D522 K1]---------+                                           |
|   PUMP_FLOW_SWITCH_INSTALLED                                             |
```

`[D522 < K0] OR [D522 > K1]`

- → MOV K0 D522

```
LD< D522 K0
OR> D522 K1
MOV K0 D522
```

### Rung 25 — surge_gap_time out of range 5..50: restore default

```text
|                                                              D523        |
|-+--[< D523 K5]---+--------------------------------------[MOV K10 D523]---|
| | SURGE_GAP_TIME |                                      SURGE_GAP_TIME   |
| |                |                                                       |
| +--[> D523 K50]--+                                                       |
|   SURGE_GAP_TIME                                                         |
```

`[D523 < K5] OR [D523 > K50]`

- → MOV K10 D523

```
LD< D523 K5
OR> D523 K50
MOV K10 D523
```

### Rung 26 — surge_max_gaps out of range 2..50: restore default

```text
|                                                              D524        |
|-+--[< D524 K2]---+---------------------------------------[MOV K5 D524]---|
| | SURGE_MAX_GAPS |                                      SURGE_MAX_GAPS   |
| |                |                                                       |
| +--[> D524 K50]--+                                                       |
|   SURGE_MAX_GAPS                                                         |
```

`[D524 < K2] OR [D524 > K50]`

- → MOV K5 D524

```
LD< D524 K2
OR> D524 K50
MOV K5 D524
```

### Rung 27 — surge_window out of range 100..18000: restore default

```text
|                                                             D525         |
|-+--[< D525 K100]----+---------------------------------[MOV K1200 D525]---|
| |  SURGE_WINDOW     |                                   SURGE_WINDOW     |
| |                   |                                                    |
| +--[> D525 K18000]--+                                                    |
|     SURGE_WINDOW                                                         |
```

`[D525 < K100] OR [D525 > K18000]`

- → MOV K1200 D525

```
LD< D525 K100
OR> D525 K18000
MOV K1200 D525
```

### Rung 28 — mode AUTO

```text
|     X1         X2                                                  M0    |
|----| |--------|/|--------------------------------------------------( )---|
|  SEL_AUTO  SEL_MANUAL                                             AUTO   |
```

`X1 AND NOT X2`

- → OUT M0

```
LD X1
ANI X2
OUT M0
```

### Rung 29 — mode MANUAL

```text
|     X1         X2                                                  M1    |
|----|/|--------| |-------------------------------------------------( )----|
|  SEL_AUTO  SEL_MANUAL                                            MANUAL  |
```

`NOT X1 AND X2`

- → OUT M1

```
LDI X1
AND X2
OUT M1
```

### Rung 30 — mode OFF

```text
|     X1         X2                                                  M2    |
|----|/|--------|/|--------------------------------------------------( )---|
|  SEL_AUTO  SEL_MANUAL                                              OFF   |
```

`NOT X1 AND NOT X2`

- → OUT M2

```
LDI X1
ANI X2
OUT M2
```

### Rung 31 — selector fault

```text
|     X1         X2                                                 M3     |
|----| |--------| |------------------------------------------------( )-----|
|  SEL_AUTO  SEL_MANUAL                                          SEL_BOTH  |
```

`X1 AND X2`

- → OUT M3

```
LD X1
AND X2
OUT M3
```

### Rung 32 — hard stop: outputs off at once

```text
|     M1                                                           M4      |
|-+--| |-----+-----------------------------------------------------( )-----|
| | MANUAL   |                                                  HARD_STOP  |
| |    M3    |                                                             |
| +---| |----+                                                             |
| | SEL_BOTH |                                                             |
| |  X0      |                                                             |
| +--|/|-----+                                                             |
| | ESTOP    |                                                             |
| |  X3      |                                                             |
| +--|/|-----+                                                             |
|   MAINS                                                                  |
```

`M1 OR M3 OR NOT X0 OR NOT X3`

- → OUT M4

```
LD M1
OR M3
ORI X0
ORI X3
OUT M4
```

### Rung 33 — mains-stable timer

```text
|   X3                                                         T0          |
|---| |--------------------------------------------------[TMR T0 D507]-----|
|  MAINS                                               MAINS MAINS_STABLE  |
```

`X3`

- → TMR T0 D507

```
LD X3
TMR T0 D507
```

### Rung 34 — mains stable

```text
|   T0                                                            M5       |
|---| |----------------------------------------------------------( )-------|
|  MAINS                                                     MAINS_STABLE  |
```

`T0`

- → OUT M5

```
LD T0
OUT M5
```

### Rung 35 — reset button pressed

```text
|   X7                                                            M20      |
|---|P|-----------------------------------------------------------( )------|
|  RESET                                                      RESET_PULSE  |
```

`↑X7`

- → OUT M20

```
LDP X7
OUT M20
```

### Rung 36 — fault 1: Emergency stop

```text
|   X0                                                             M201    |
|---|/|-------------------------------------------------------------(S)----|
|  ESTOP                                                          FAULT_1  |
```

`NOT X0`

- → SET M201

```
LDI X0
SET M201
```

### Rung 37 — fault 1: condition still present

```text
|   X0                                                         M241        |
|---|/|---------------------------------------------------------( )--------|
|  ESTOP                                                  FAULT_1_PRESENT  |
```

`NOT X0`

- → OUT M241

```
LDI X0
OUT M241
```

### Rung 38 — fault 1: cleared by reset

```text
|      M20           M241                                          M201    |
|------| |------------|/|-------------------------------------------(R)----|
|  RESET_PULSE  FAULT_1_PRESENT                                   FAULT_1  |
```

`M20 AND NOT M241`

- → RST M201

```
LD M20
ANI M241
RST M201
```

### Rung 39 — fault 2: Thermal overload

```text
|    X22                                                           M202    |
|----| |------------------------------------------------------------(S)----|
|  OVERLOAD                                                       FAULT_2  |
```

`X22`

- → SET M202

```
LD X22
SET M202
```

### Rung 40 — fault 2: condition still present

```text
|    X22                                                       M242        |
|----| |--------------------------------------------------------( )--------|
|  OVERLOAD                                               FAULT_2_PRESENT  |
```

`X22`

- → OUT M242

```
LD X22
OUT M242
```

### Rung 41 — fault 2: cleared by reset

```text
|      M20           M242                                          M202    |
|------| |------------|/|-------------------------------------------(R)----|
|  RESET_PULSE  FAULT_2_PRESENT                                   FAULT_2  |
```

`M20 AND NOT M242`

- → RST M202

```
LD M20
ANI M242
RST M202
```

### Rung 42 — fault 5: selector both on (not latched)

```text
|     M3                                                           M205    |
|----| |------------------------------------------------------------( )----|
|  SEL_BOTH                                                       FAULT_5  |
```

`M3`

- → OUT M205

```
LD M3
OUT M205
```

### Rung 43 — pool: button pressed (AUTO only)

```text
|    X20      M0     X0                                           M142     |
|----|P|------| |----| |------------------------------------------( )------|
|  POOL_BTN  AUTO   ESTOP                                      POOL_PRESS  |
```

`↑X20 AND M0 AND X0`

- → OUT M142

```
LDP X20
AND M0
AND X0
OUT M142
```

### Rung 44 — pool: press while running

```text
|     M142       M120                                           M143       |
|-----| |--------| |--------------------------------------------( )--------|
|  POOL_PRESS  REQ_POOL                                    POOL_PRESS_OFF  |
```

`M142 AND M120`

- → OUT M143

```
LD M142
AND M120
OUT M143
```

### Rung 45 — pool: start request

```text
|     M142       M120                                              M120    |
|-----| |--------|/|-----------------------------------------------(S)-----|
|  POOL_PRESS  REQ_POOL                                          REQ_POOL  |
```

`M142 AND NOT M120`

- → SET M120

```
LD M142
ANI M120
SET M120
```

### Rung 46 — pool: count run minutes

```text
|                   M8014                                       D128       |
|---[= D102 K3]------|P|-------------------------------------[INC D128]----|
|   STATE_POOL    CLOCK_1MIN                                FILL_MIN_POOL  |
```

`[D102 = K3] AND ↑M8014`

- → INC D128

```
LD= D102 K3
ANDP M8014
INC D128
```

### Rung 47 — pool: run minutes reset

```text
|    M120                                                      D128        |
|----|/|---------------------------------------------------[MOV K0 D128]---|
|  REQ_POOL                                                FILL_MIN_POOL   |
```

`NOT M120`

- → MOV K0 D128

```
LDI M120
MOV K0 D128
```

### Rung 48 — pool: request ends (press, max time, mode, mains, e-stop, dry well, lockout, pool fault)

```text
|        M143                                                      M120    |
|-+------| |-------------------+-----------------------------------(R)-----|
| | POOL_PRESS_OFF             |                                 REQ_POOL  |
| |                            |                                           |
| +-------[>= D128 D519]-------+                                           |
| | FILL_MIN_POOL POOL_MAX_RUN |                                           |
| |  M0                        |                                           |
| +--|/|-----------------------+                                           |
| | AUTO                       |                                           |
| |  X3                        |                                           |
| +--|/|-----------------------+                                           |
| | MAINS                      |                                           |
| |  X0                        |                                           |
| +--|/|-----------------------+                                           |
| | ESTOP                      |                                           |
| |   M158                     |                                           |
| +----| |---------------------+                                           |
| | DRY_EVENT                  |                                           |
| |                            |                                           |
| +--[= D103 K9]---------------+                                           |
| |  STATE_PUMP                |                                           |
| |      M127                  |                                           |
| +-------| |------------------+                                           |
|   ZONE_FAULT_POOL                                                        |
```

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

### Rung 49 — pool has priority: tanks yield

```text
|    M120                                                        M140      |
|----| |---------------------------------------------------------( )-------|
|  REQ_POOL                                                  TANKS_MASKED  |
```

`M120`

- → OUT M140

```
LD M120
OUT M140
```

### Rung 50 — water moving: pump switch if installed, else the pipe switch of an open valve

```text
|                                  X24                                                         M160      |
|-+--------[= D522 K1]-------------| |------------------------------------------------+--------( )-------|
| | PUMP_FLOW_SWITCH_INSTALLED  FLOW_PUMP                                             |    WATER_MOVING  |
| |                                                             M11         X21       |                  |
| +--------[= D522 K0]-----------------[= D520 K1]--------------| |---------| |-------+                  |
| | PUMP_FLOW_SWITCH_INSTALLED  IRR_FLOW_SWITCH_INSTALLED  CMD_VALVE_IRR  FLOW_IRR    |                  |
| |                                  M12           X4                                 |                  |
| +--------[= D522 K0]---------------| |-----------| |--------------------------------+                  |
| | PUMP_FLOW_SWITCH_INSTALLED  CMD_VALVE_HOME  FLOW_HOME                             |                  |
| |                                                              M13           X25    |                  |
| +--------[= D522 K0]-----------------[= D521 K1]---------------| |-----------| |----+                  |
|   PUMP_FLOW_SWITCH_INSTALLED  POOL_FLOW_SWITCH_INSTALLED  CMD_VALVE_POOL  FLOW_POOL                    |
```

`([D522 = K1] AND X24) OR ([D522 = K0] AND [D520 = K1] AND M11 AND X21) OR ([D522 = K0] AND M12 AND X4) OR ([D522 = K0] AND [D521 = K1] AND M13 AND X25)`

- → OUT M160

```
LD= D522 K1
AND X24
LD= D522 K0
AND= D520 K1
AND M11
AND X21
ORB
LD= D522 K0
AND M12
AND X4
ORB
LD= D522 K0
AND= D521 K1
AND M13
AND X25
ORB
OUT M160
```

### Rung 51 — dry-well check active: pump switch installed, or an open valve has a pipe switch

```text
|                                                                 M161     |
|-+--------[= D522 K1]--------------------+-----------------------( )------|
| | PUMP_FLOW_SWITCH_INSTALLED            |                    FLOW_CHECK  |
| |                              M105     |                                |
| +--------[= D520 K1]-----------| |------+                                |
| | IRR_FLOW_SWITCH_INSTALLED  KEEP_IRR   |                                |
| |   M115                                |                                |
| +----| |--------------------------------+                                |
| | KEEP_HOME                             |                                |
| |                               M125    |                                |
| +--------[= D521 K1]-------------| |----+                                |
|   POOL_FLOW_SWITCH_INSTALLED  KEEP_POOL                                  |
```

`[D522 = K1] OR ([D520 = K1] AND M105) OR (M115) OR ([D521 = K1] AND M125)`

- → OUT M161

```
LD= D522 K1
LD= D520 K1
AND M105
ORB
LD M115
ORB
LD= D521 K1
AND M125
ORB
OUT M161
```

### Rung 52 — irr: float on debounce

```text
|     X5                                                  T10              |
|-----| |-------------------------------------------[TMR T10 D500]---------|
|  FLOAT_IRR                                  FLOAT_ON_IRR FLOAT_DEBOUNCE  |
```

`X5`

- → TMR T10 D500

```
LD X5
TMR T10 D500
```

### Rung 53 — irr: float off debounce

```text
|     X5                                                 T11               |
|-----|/|-------------------------------------------[TMR T11 D500]---------|
|  FLOAT_IRR                                 FLOAT_OFF_IRR FLOAT_DEBOUNCE  |
```

`NOT X5`

- → TMR T11 D500

```
LDI X5
TMR T11 D500
```

### Rung 54 — irr: float calls

```text
|      T10                                                       M103      |
|------| |-------------------------------------------------------(S)-------|
|  FLOAT_ON_IRR                                              FLOAT_DB_IRR  |
```

`T10`

- → SET M103

```
LD T10
SET M103
```

### Rung 55 — irr: float satisfied

```text
|       T11                                                      M103      |
|-------| |------------------------------------------------------(R)-------|
|  FLOAT_OFF_IRR                                             FLOAT_DB_IRR  |
```

`T11`

- → RST M103

```
LD T11
RST M103
```

### Rung 56 — irr: count refill minutes

```text
|      M103       M100      M8014                               D120       |
|------| |---------|/|-------|P|-----------------------------[INC D120]----|
|  FLOAT_DB_IRR  REQ_IRR  CLOCK_1MIN                       REFILL_MIN_IRR  |
```

`M103 AND NOT M100 AND ↑M8014`

- → INC D120

```
LD M103
ANI M100
ANDP M8014
INC D120
```

### Rung 57 — irr: refill count reset

```text
|      M103                                                    D120        |
|------|/|-------------------------------------------------[MOV K0 D120]---|
|  FLOAT_DB_IRR                                           REFILL_MIN_IRR   |
```

`NOT M103`

- → MOV K0 D120

```
LDI M103
MOV K0 D120
```

### Rung 58 — irr: request after refill delay, or at once if the pump already runs

```text
|      M103                                                        M100    |
|------| |------+---------[>= D120 D513]----------+-----------------(S)----|
|  FLOAT_DB_IRR | REFILL_MIN_IRR REFILL_DELAY_IRR |               REQ_IRR  |
|               |  M153                           |                        |
|               +---| |---------------------------+                        |
|                 PUMP_ON                                                  |
```

`M103 AND ([D120 >= D513] OR M153)`

- → SET M100

```
LD M103
LD>= D120 D513
OR M153
ANB
SET M100
```

### Rung 59 — irr: count overrun minutes

```text
|      M103       M100      M8014                              D123        |
|------|/|---------| |-------|P|----------------------------[INC D123]-----|
|  FLOAT_DB_IRR  REQ_IRR  CLOCK_1MIN                      OVERRUN_MIN_IRR  |
```

`NOT M103 AND M100 AND ↑M8014`

- → INC D123

```
LDI M103
AND M100
ANDP M8014
INC D123
```

### Rung 60 — irr: overrun count reset

```text
|      M103                                                    D123        |
|------| |-------------------------------------------------[MOV K0 D123]---|
|  FLOAT_DB_IRR                                           OVERRUN_MIN_IRR  |
```

`M103`

- → MOV K0 D123

```
LD M103
MOV K0 D123
```

### Rung 61 — irr: request ends after overrun

```text
|      M103                                                        M100    |
|------|/|-------------[>= D123 D515]-------------------------------(R)----|
|  FLOAT_DB_IRR  OVERRUN_MIN_IRR OVERRUN_IRR                      REQ_IRR  |
```

`NOT M103 AND [D123 >= D515]`

- → RST M100

```
LDI M103
AND>= D123 D515
RST M100
```

### Rung 62 — home: float on debounce

```text
|      X6                                                T20               |
|-----| |-------------------------------------------[TMR T20 D500]---------|
|  FLOAT_HOME                                FLOAT_ON_HOME FLOAT_DEBOUNCE  |
```

`X6`

- → TMR T20 D500

```
LD X6
TMR T20 D500
```

### Rung 63 — home: float off debounce

```text
|      X6                                                T21               |
|-----|/|------------------------------------------[TMR T21 D500]----------|
|  FLOAT_HOME                               FLOAT_OFF_HOME FLOAT_DEBOUNCE  |
```

`NOT X6`

- → TMR T21 D500

```
LDI X6
TMR T21 D500
```

### Rung 64 — home: float calls

```text
|       T20                                                     M113       |
|-------| |------------------------------------------------------(S)-------|
|  FLOAT_ON_HOME                                            FLOAT_DB_HOME  |
```

`T20`

- → SET M113

```
LD T20
SET M113
```

### Rung 65 — home: float satisfied

```text
|       T21                                                     M113       |
|-------| |------------------------------------------------------(R)-------|
|  FLOAT_OFF_HOME                                           FLOAT_DB_HOME  |
```

`T21`

- → RST M113

```
LD T21
RST M113
```

### Rung 66 — home: count refill minutes

```text
|      M113         M110      M8014                            D121        |
|-------| |---------|/|--------|P|--------------------------[INC D121]-----|
|  FLOAT_DB_HOME  REQ_HOME  CLOCK_1MIN                    REFILL_MIN_HOME  |
```

`M113 AND NOT M110 AND ↑M8014`

- → INC D121

```
LD M113
ANI M110
ANDP M8014
INC D121
```

### Rung 67 — home: refill count reset

```text
|      M113                                                    D121        |
|-------|/|------------------------------------------------[MOV K0 D121]---|
|  FLOAT_DB_HOME                                          REFILL_MIN_HOME  |
```

`NOT M113`

- → MOV K0 D121

```
LDI M113
MOV K0 D121
```

### Rung 68 — home: request after refill delay, or at once if the pump already runs

```text
|      M113                                                        M110    |
|-------| |------+----------[>= D121 D514]-----------+-------------(S)-----|
|  FLOAT_DB_HOME | REFILL_MIN_HOME REFILL_DELAY_HOME |           REQ_HOME  |
|                |  M153                             |                     |
|                +---| |-----------------------------+                     |
|                  PUMP_ON                                                 |
```

`M113 AND ([D121 >= D514] OR M153)`

- → SET M110

```
LD M113
LD>= D121 D514
OR M153
ANB
SET M110
```

### Rung 69 — home: count overrun minutes

```text
|      M113         M110      M8014                            D124        |
|-------|/|---------| |--------|P|--------------------------[INC D124]-----|
|  FLOAT_DB_HOME  REQ_HOME  CLOCK_1MIN                   OVERRUN_MIN_HOME  |
```

`NOT M113 AND M110 AND ↑M8014`

- → INC D124

```
LDI M113
AND M110
ANDP M8014
INC D124
```

### Rung 70 — home: overrun count reset

```text
|      M113                                                    D124        |
|-------| |-----------------------------------------------[MOV K0 D124]----|
|  FLOAT_DB_HOME                                         OVERRUN_MIN_HOME  |
```

`M113`

- → MOV K0 D124

```
LD M113
MOV K0 D124
```

### Rung 71 — home: request ends after overrun

```text
|      M113                                                        M110    |
|-------|/|--------------[>= D124 D516]----------------------------(R)-----|
|  FLOAT_DB_HOME  OVERRUN_MIN_HOME OVERRUN_HOME                  REQ_HOME  |
```

`NOT M113 AND [D124 >= D516]`

- → RST M110

```
LDI M113
AND>= D124 D516
RST M110
```

### Rung 72 — irr: pipe flow must appear

```text
|                                              X21                   T13             |
|---[= D100 K2]----------[= D520 K1]-----------|/|-------------[TMR T13 D503]--------|
|    STATE_IRR    IRR_FLOW_SWITCH_INSTALLED  FLOW_IRR     PIPE_PROVE_IRR FLOW_PROVE  |
```

`[D100 = K2] AND [D520 = K1] AND NOT X21`

- → TMR T13 D503

```
LD= D100 K2
AND= D520 K1
ANI X21
TMR T13 D503
```

### Rung 73 — irr: pipe flow lost while water moves elsewhere

```text
|                                              X21         M160                   T14            |
|---[= D100 K3]----------[= D520 K1]-----------|/|---------| |--------------[TMR T14 D504]-------|
|    STATE_IRR    IRR_FLOW_SWITCH_INSTALLED  FLOW_IRR  WATER_MOVING     PIPE_LOSS_IRR FLOW_LOSS  |
```

`[D100 = K3] AND [D520 = K1] AND NOT X21 AND M160`

- → TMR T14 D504

```
LD= D100 K3
AND= D520 K1
ANI X21
AND M160
TMR T14 D504
```

### Rung 74 — fault 7: Irrigation pipe no flow

```text
|        T13           M157                                        M207    |
|-+------| |------------| |-----+-----------------------------------(S)----|
| | PIPE_PROVE_IRR  FLOW_PROVEN |                                 FAULT_7  |
| |      T14                    |                                          |
| +------| |--------------------+                                          |
|   PIPE_LOSS_IRR                                                          |
```

`(T13 AND M157) OR T14`

- → SET M207

```
LD T13
AND M157
OR T14
SET M207
```

### Rung 75 — fault 7: condition still present

```text
|        T13                                                   M247        |
|-+------| |-------+--------------------------------------------( )--------|
| | PIPE_PROVE_IRR |                                      FAULT_7_PRESENT  |
| |      T14       |                                                       |
| +------| |-------+                                                       |
|   PIPE_LOSS_IRR                                                          |
```

`T13 OR T14`

- → OUT M247

```
LD T13
OR T14
OUT M247
```

### Rung 76 — fault 7: cleared by reset

```text
|      M20           M247                                          M207    |
|------| |------------|/|-------------------------------------------(R)----|
|  RESET_PULSE  FAULT_7_PRESENT                                   FAULT_7  |
```

`M20 AND NOT M247`

- → RST M207

```
LD M20
ANI M247
RST M207
```

### Rung 77 — irr: count fill minutes

```text
|                   M8014                                        D126      |
|---[= D100 K3]------|P|--------------------------------------[INC D126]---|
|    STATE_IRR    CLOCK_1MIN                                 FILL_MIN_IRR  |
```

`[D100 = K3] AND ↑M8014`

- → INC D126

```
LD= D100 K3
ANDP M8014
INC D126
```

### Rung 78 — irr: fill minutes reset

```text
|                                                              D126        |
|---[<> D100 K3]-------------------------------------------[MOV K0 D126]---|
|    STATE_IRR                                             FILL_MIN_IRR    |
```

`[D100 <> K3]`

- → MOV K0 D126

```
LD<> D100 K3
MOV K0 D126
```

### Rung 79 — fault 9: Irrigation fill timeout

```text
|                                                                  M209    |
|---[= D100 K3]----------[>= D126 D517]-----------------------------(S)----|
|    STATE_IRR    FILL_MIN_IRR FILL_TIMEOUT_IRR                   FAULT_9  |
```

`[D100 = K3] AND [D126 >= D517]`

- → SET M209

```
LD= D100 K3
AND>= D126 D517
SET M209
```

### Rung 80 — fault 9: condition still present

```text
|  M8000                                                       M249        |
|---|/|---------------------------------------------------------( )--------|
|  ALWAYS                                                 FAULT_9_PRESENT  |
```

`NOT M8000`

- → OUT M249

```
LDI M8000
OUT M249
```

### Rung 81 — fault 9: cleared by reset

```text
|      M20           M249                                          M209    |
|------| |------------|/|-------------------------------------------(R)----|
|  RESET_PULSE  FAULT_9_PRESENT                                   FAULT_9  |
```

`M20 AND NOT M249`

- → RST M209

```
LD M20
ANI M249
RST M209
```

### Rung 82 — irr: zone fault latched

```text
|    M207                                                       M107       |
|-+---| |---+---------------------------------------------------( )--------|
| | FAULT_7 |                                              ZONE_FAULT_IRR  |
| |  M209   |                                                              |
| +---| |---+                                                              |
|   FAULT_9                                                                |
```

`M207 OR M209`

- → OUT M107

```
LD M207
OR M209
OUT M107
```

### Rung 83 — irr: request allowed now

```text
|   M100     M0       M4          M141            M107           M140           M104    |
|----| |-----| |------|/|----------|/|------------|/|------------|/|------------( )-----|
|  REQ_IRR  AUTO   HARD_STOP  ZONES_BLOCKED  ZONE_FAULT_IRR  TANKS_MASKED     WANT_IRR  |
```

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

### Rung 84 — irr: flow proof

```text
|                                X21                                           M102     |
|-+--------[= D520 K1]-----------| |------------------------------------+-------( )-----|
| | IRR_FLOW_SWITCH_INSTALLED  FLOW_IRR                                 |    PROOF_IRR  |
| |                                                           X24       |               |
| +--------[= D520 K0]----------------[= D522 K1]-------------| |-------+               |
| | IRR_FLOW_SWITCH_INSTALLED  PUMP_FLOW_SWITCH_INSTALLED  FLOW_PUMP    |               |
| |                                                            M154     |               |
| +--------[= D520 K0]----------------[= D522 K0]--------------| |------+               |
|   IRR_FLOW_SWITCH_INSTALLED  PUMP_FLOW_SWITCH_INSTALLED  PUMP_RUNNING                 |
```

`([D520 = K1] AND X21) OR ([D520 = K0] AND [D522 = K1] AND X24) OR ([D520 = K0] AND [D522 = K0] AND M154)`

- → OUT M102

```
LD= D520 K1
AND X21
LD= D520 K0
AND= D522 K1
AND X24
ORB
LD= D520 K0
AND= D522 K0
AND M154
ORB
OUT M102
```

### Rung 85 — irr: IDLE -> OPENING

```text
|                   M104                                       D100        |
|---[= D100 K0]-----| |------------------------------------[MOV K1 D100]---|
|    STATE_IRR    WANT_IRR                                   STATE_IRR     |
```

`[D100 = K0] AND M104`

- → MOV K1 D100

```
LD= D100 K0
AND M104
MOV K1 D100
```

### Rung 86 — irr: OPENING -> PROVING (valve open, pump running)

```text
|                     M101           M154                      D100        |
|---[= D100 K1]--------| |-----------| |-------------------[MOV K2 D100]---|
|    STATE_IRR    VALVE_EST_IRR  PUMP_RUNNING                STATE_IRR     |
```

`[D100 = K1] AND M101 AND M154`

- → MOV K2 D100

```
LD= D100 K1
AND M101
AND M154
MOV K2 D100
```

### Rung 87 — irr: PROVING -> FILLING

```text
|                   M102                                       D100        |
|---[= D100 K2]------| |-----------------------------------[MOV K3 D100]---|
|    STATE_IRR    PROOF_IRR                                  STATE_IRR     |
```

`[D100 = K2] AND M102`

- → MOV K3 D100

```
LD= D100 K2
AND M102
MOV K3 D100
```

### Rung 88 — irr: request gone -> CLOSING

```text
|                     M104                                     D100        |
|-+--[= D100 K1]--+---|/|----------------------------------[MOV K4 D100]---|
| |   STATE_IRR   | WANT_IRR                                 STATE_IRR     |
| |               |                                                        |
| +--[= D100 K2]--+                                                        |
| |   STATE_IRR   |                                                        |
| |               |                                                        |
| +--[= D100 K3]--+                                                        |
|     STATE_IRR                                                            |
```

`([D100 = K1] OR [D100 = K2] OR [D100 = K3]) AND NOT M104`

- → MOV K4 D100

```
LD= D100 K1
OR= D100 K2
OR= D100 K3
ANI M104
MOV K4 D100
```

### Rung 89 — irr: request back while closing

```text
|                   M104                                       D100        |
|---[= D100 K4]-----| |------------------------------------[MOV K1 D100]---|
|    STATE_IRR    WANT_IRR                                   STATE_IRR     |
```

`[D100 = K4] AND M104`

- → MOV K1 D100

```
LD= D100 K4
AND M104
MOV K1 D100
```

### Rung 90 — irr: another valve stays open, or pump stopped for the close delay and the contactor really open (or welded fault holds the pool valve open)

```text
|     M115                                                       M106      |
|-+----| |-------------------------------------------+-----------( )-------|
| | KEEP_HOME                                        |       CLOSE_OK_IRR  |
| |   M125                                           |                     |
| +----| |-------------------------------------------+                     |
| | KEEP_POOL                                        |                     |
| |  M153             M152                 X23       |                     |
| +---|/|-------------| |-----------+------|/|------++                     |
|   PUMP_ON  PUMP_STOPPED_FOR_CLOSE | CONTACTOR_AUX |                      |
|                                   |  M204         |                      |
|                                   +---| |---------+                      |
|                                     FAULT_4                              |
```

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

### Rung 91 — irr: CLOSING -> IDLE

```text
|                     M106           M107                      D100        |
|---[= D100 K4]-------| |------------|/|-------------------[MOV K0 D100]---|
|    STATE_IRR    CLOSE_OK_IRR  ZONE_FAULT_IRR               STATE_IRR     |
```

`[D100 = K4] AND M106 AND NOT M107`

- → MOV K0 D100

```
LD= D100 K4
AND M106
ANI M107
MOV K0 D100
```

### Rung 92 — irr: CLOSING -> FAULT

```text
|                     M106           M107                      D100        |
|---[= D100 K4]-------| |------------| |-------------------[MOV K9 D100]---|
|    STATE_IRR    CLOSE_OK_IRR  ZONE_FAULT_IRR               STATE_IRR     |
```

`[D100 = K4] AND M106 AND M107`

- → MOV K9 D100

```
LD= D100 K4
AND M106
AND M107
MOV K9 D100
```

### Rung 93 — irr: fault cleared by reset -> IDLE

```text
|                      M107                                    D100        |
|---[= D100 K9]--------|/|---------------------------------[MOV K0 D100]---|
|    STATE_IRR    ZONE_FAULT_IRR                             STATE_IRR     |
```

`[D100 = K9] AND NOT M107`

- → MOV K0 D100

```
LD= D100 K9
ANI M107
MOV K0 D100
```

### Rung 94 — irr: valve command

```text
|                                                                M11       |
|-+--[= D100 K1]--+----------------------------------------------( )-------|
| |   STATE_IRR   |                                         CMD_VALVE_IRR  |
| |               |                                                        |
| +--[= D100 K2]--+                                                        |
| |   STATE_IRR   |                                                        |
| |               |                                                        |
| +--[= D100 K3]--+                                                        |
| |   STATE_IRR   |                                                        |
| |               |                                                        |
| +--[= D100 K4]--+                                                        |
|     STATE_IRR                                                            |
```

`[D100 = K1] OR [D100 = K2] OR [D100 = K3] OR [D100 = K4]`

- → OUT M11

```
LD= D100 K1
OR= D100 K2
OR= D100 K3
OR= D100 K4
OUT M11
```

### Rung 95 — irr: valve-open delay

```text
|       M11                                             T12                |
|-------| |----------------------------------------[TMR T12 D501]----------|
|  CMD_VALVE_IRR                           VALVE_EST_IRR VALVE_OPEN_DELAY  |
```

`M11`

- → TMR T12 D501

```
LD M11
TMR T12 D501
```

### Rung 96 — irr: valve established

```text
|       T12                                                     M101       |
|-------| |------------------------------------------------------( )-------|
|  VALVE_EST_IRR                                            VALVE_EST_IRR  |
```

`T12`

- → OUT M101

```
LD T12
OUT M101
```

### Rung 97 — irr: valve established and staying open

```text
|      M101                                                        M105    |
|-------| |------+--[= D100 K1]--+---------------------------------( )-----|
|  VALVE_EST_IRR |   STATE_IRR   |                               KEEP_IRR  |
|                |               |                                         |
|                +--[= D100 K2]--+                                         |
|                |   STATE_IRR   |                                         |
|                |               |                                         |
|                +--[= D100 K3]--+                                         |
|                    STATE_IRR                                             |
```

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

### Rung 98 — home: pipe flow must appear

```text
|                 M8000      X4                           T23              |
|---[= D101 K2]----| |-------|/|---------------------[TMR T23 D503]--------|
|   STATE_HOME    ALWAYS  FLOW_HOME            PIPE_PROVE_HOME FLOW_PROVE  |
```

`[D101 = K2] AND M8000 AND NOT X4`

- → TMR T23 D503

```
LD= D101 K2
AND M8000
ANI X4
TMR T23 D503
```

### Rung 99 — home: pipe flow lost while water moves elsewhere

```text
|                 M8000      X4          M160                   T24             |
|---[= D101 K3]----| |-------|/|---------| |---------------[TMR T24 D504]-------|
|   STATE_HOME    ALWAYS  FLOW_HOME  WATER_MOVING     PIPE_LOSS_HOME FLOW_LOSS  |
```

`[D101 = K3] AND M8000 AND NOT X4 AND M160`

- → TMR T24 D504

```
LD= D101 K3
AND M8000
ANI X4
AND M160
TMR T24 D504
```

### Rung 100 — fault 8: Home pipe no flow

```text
|         T23           M157                                       M208    |
|-+-------| |------------| |-----+----------------------------------(S)----|
| | PIPE_PROVE_HOME  FLOW_PROVEN |                                FAULT_8  |
| |      T24                     |                                         |
| +------| |---------------------+                                         |
|   PIPE_LOSS_HOME                                                         |
```

`(T23 AND M157) OR T24`

- → SET M208

```
LD T23
AND M157
OR T24
SET M208
```

### Rung 101 — fault 8: condition still present

```text
|         T23                                                  M248        |
|-+-------| |-------+-------------------------------------------( )--------|
| | PIPE_PROVE_HOME |                                     FAULT_8_PRESENT  |
| |      T24        |                                                      |
| +------| |--------+                                                      |
|   PIPE_LOSS_HOME                                                         |
```

`T23 OR T24`

- → OUT M248

```
LD T23
OR T24
OUT M248
```

### Rung 102 — fault 8: cleared by reset

```text
|      M20           M248                                          M208    |
|------| |------------|/|-------------------------------------------(R)----|
|  RESET_PULSE  FAULT_8_PRESENT                                   FAULT_8  |
```

`M20 AND NOT M248`

- → RST M208

```
LD M20
ANI M248
RST M208
```

### Rung 103 — home: count fill minutes

```text
|                   M8014                                       D127       |
|---[= D101 K3]------|P|-------------------------------------[INC D127]----|
|   STATE_HOME    CLOCK_1MIN                                FILL_MIN_HOME  |
```

`[D101 = K3] AND ↑M8014`

- → INC D127

```
LD= D101 K3
ANDP M8014
INC D127
```

### Rung 104 — home: fill minutes reset

```text
|                                                              D127        |
|---[<> D101 K3]-------------------------------------------[MOV K0 D127]---|
|    STATE_HOME                                            FILL_MIN_HOME   |
```

`[D101 <> K3]`

- → MOV K0 D127

```
LD<> D101 K3
MOV K0 D127
```

### Rung 105 — fault 10: Home fill timeout

```text
|                                                                  M210    |
|---[= D101 K3]-----------[>= D127 D518]---------------------------(S)-----|
|   STATE_HOME    FILL_MIN_HOME FILL_TIMEOUT_HOME                FAULT_10  |
```

`[D101 = K3] AND [D127 >= D518]`

- → SET M210

```
LD= D101 K3
AND>= D127 D518
SET M210
```

### Rung 106 — fault 10: condition still present

```text
|  M8000                                                       M250        |
|---|/|--------------------------------------------------------( )---------|
|  ALWAYS                                                FAULT_10_PRESENT  |
```

`NOT M8000`

- → OUT M250

```
LDI M8000
OUT M250
```

### Rung 107 — fault 10: cleared by reset

```text
|      M20            M250                                         M210    |
|------| |------------|/|------------------------------------------(R)-----|
|  RESET_PULSE  FAULT_10_PRESENT                                 FAULT_10  |
```

`M20 AND NOT M250`

- → RST M210

```
LD M20
ANI M250
RST M210
```

### Rung 108 — home: zone fault latched

```text
|    M208                                                      M117        |
|-+---| |----+--------------------------------------------------( )--------|
| | FAULT_8  |                                            ZONE_FAULT_HOME  |
| |   M210   |                                                             |
| +---| |----+                                                             |
|   FAULT_10                                                               |
```

`M208 OR M210`

- → OUT M117

```
LD M208
OR M210
OUT M117
```

### Rung 109 — home: request allowed now

```text
|    M110     M0       M4          M141            M117            M140           M114     |
|----| |------| |------|/|----------|/|-------------|/|------------|/|-------------( )-----|
|  REQ_HOME  AUTO   HARD_STOP  ZONES_BLOCKED  ZONE_FAULT_HOME  TANKS_MASKED     WANT_HOME  |
```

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

### Rung 110 — home: flow proof

```text
|     X4                                                          M112     |
|-----| |---------------------------------------------------------( )------|
|  FLOW_HOME                                                   PROOF_HOME  |
```

`X4`

- → OUT M112

```
LD X4
OUT M112
```

### Rung 111 — home: IDLE -> OPENING

```text
|                   M114                                       D101        |
|---[= D101 K0]------| |-----------------------------------[MOV K1 D101]---|
|   STATE_HOME    WANT_HOME                                 STATE_HOME     |
```

`[D101 = K0] AND M114`

- → MOV K1 D101

```
LD= D101 K0
AND M114
MOV K1 D101
```

### Rung 112 — home: OPENING -> PROVING (valve open, pump running)

```text
|                      M111           M154                     D101        |
|---[= D101 K1]--------| |------------| |------------------[MOV K2 D101]---|
|   STATE_HOME    VALVE_EST_HOME  PUMP_RUNNING              STATE_HOME     |
```

`[D101 = K1] AND M111 AND M154`

- → MOV K2 D101

```
LD= D101 K1
AND M111
AND M154
MOV K2 D101
```

### Rung 113 — home: PROVING -> FILLING

```text
|                    M112                                      D101        |
|---[= D101 K2]------| |-----------------------------------[MOV K3 D101]---|
|   STATE_HOME    PROOF_HOME                                STATE_HOME     |
```

`[D101 = K2] AND M112`

- → MOV K3 D101

```
LD= D101 K2
AND M112
MOV K3 D101
```

### Rung 114 — home: request gone -> CLOSING

```text
|                     M114                                     D101        |
|-+--[= D101 K1]--+----|/|---------------------------------[MOV K4 D101]---|
| |  STATE_HOME   | WANT_HOME                               STATE_HOME     |
| |               |                                                        |
| +--[= D101 K2]--+                                                        |
| |  STATE_HOME   |                                                        |
| |               |                                                        |
| +--[= D101 K3]--+                                                        |
|    STATE_HOME                                                            |
```

`([D101 = K1] OR [D101 = K2] OR [D101 = K3]) AND NOT M114`

- → MOV K4 D101

```
LD= D101 K1
OR= D101 K2
OR= D101 K3
ANI M114
MOV K4 D101
```

### Rung 115 — home: request back while closing

```text
|                   M114                                       D101        |
|---[= D101 K4]------| |-----------------------------------[MOV K1 D101]---|
|   STATE_HOME    WANT_HOME                                 STATE_HOME     |
```

`[D101 = K4] AND M114`

- → MOV K1 D101

```
LD= D101 K4
AND M114
MOV K1 D101
```

### Rung 116 — home: another valve stays open, or pump stopped for the close delay and the contactor really open (or welded fault holds the pool valve open)

```text
|     M105                                                      M116       |
|-+---| |--------------------------------------------+-----------( )-------|
| | KEEP_IRR                                         |      CLOSE_OK_HOME  |
| |   M125                                           |                     |
| +----| |-------------------------------------------+                     |
| | KEEP_POOL                                        |                     |
| |  M153             M152                 X23       |                     |
| +---|/|-------------| |-----------+------|/|------++                     |
|   PUMP_ON  PUMP_STOPPED_FOR_CLOSE | CONTACTOR_AUX |                      |
|                                   |  M204         |                      |
|                                   +---| |---------+                      |
|                                     FAULT_4                              |
```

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

### Rung 117 — home: CLOSING -> IDLE

```text
|                     M116            M117                     D101        |
|---[= D101 K4]--------| |-------------|/|-----------------[MOV K0 D101]---|
|   STATE_HOME    CLOSE_OK_HOME  ZONE_FAULT_HOME            STATE_HOME     |
```

`[D101 = K4] AND M116 AND NOT M117`

- → MOV K0 D101

```
LD= D101 K4
AND M116
ANI M117
MOV K0 D101
```

### Rung 118 — home: CLOSING -> FAULT

```text
|                     M116            M117                     D101        |
|---[= D101 K4]--------| |-------------| |-----------------[MOV K9 D101]---|
|   STATE_HOME    CLOSE_OK_HOME  ZONE_FAULT_HOME            STATE_HOME     |
```

`[D101 = K4] AND M116 AND M117`

- → MOV K9 D101

```
LD= D101 K4
AND M116
AND M117
MOV K9 D101
```

### Rung 119 — home: fault cleared by reset -> IDLE

```text
|                      M117                                    D101        |
|---[= D101 K9]---------|/|--------------------------------[MOV K0 D101]---|
|   STATE_HOME    ZONE_FAULT_HOME                           STATE_HOME     |
```

`[D101 = K9] AND NOT M117`

- → MOV K0 D101

```
LD= D101 K9
ANI M117
MOV K0 D101
```

### Rung 120 — home: valve command

```text
|                                                               M12        |
|-+--[= D101 K1]--+---------------------------------------------( )--------|
| |  STATE_HOME   |                                        CMD_VALVE_HOME  |
| |               |                                                        |
| +--[= D101 K2]--+                                                        |
| |  STATE_HOME   |                                                        |
| |               |                                                        |
| +--[= D101 K3]--+                                                        |
| |  STATE_HOME   |                                                        |
| |               |                                                        |
| +--[= D101 K4]--+                                                        |
|    STATE_HOME                                                            |
```

`[D101 = K1] OR [D101 = K2] OR [D101 = K3] OR [D101 = K4]`

- → OUT M12

```
LD= D101 K1
OR= D101 K2
OR= D101 K3
OR= D101 K4
OUT M12
```

### Rung 121 — home: valve-open delay

```text
|       M12                                             T22                |
|-------| |---------------------------------------[TMR T22 D501]-----------|
|  CMD_VALVE_HOME                         VALVE_EST_HOME VALVE_OPEN_DELAY  |
```

`M12`

- → TMR T22 D501

```
LD M12
TMR T22 D501
```

### Rung 122 — home: valve established

```text
|       T22                                                     M111       |
|-------| |-----------------------------------------------------( )--------|
|  VALVE_EST_HOME                                          VALVE_EST_HOME  |
```

`T22`

- → OUT M111

```
LD T22
OUT M111
```

### Rung 123 — home: valve established and staying open

```text
|       M111                                                      M115     |
|-------| |-------+--[= D101 K1]--+--------------------------------( )-----|
|  VALVE_EST_HOME |  STATE_HOME   |                             KEEP_HOME  |
|                 |               |                                        |
|                 +--[= D101 K2]--+                                        |
|                 |  STATE_HOME   |                                        |
|                 |               |                                        |
|                 +--[= D101 K3]--+                                        |
|                    STATE_HOME                                            |
```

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

### Rung 124 — pool: pipe flow must appear

```text
|                                                X25                   T33              |
|---[= D102 K2]----------[= D521 K1]-------------|/|--------------[TMR T33 D503]--------|
|   STATE_POOL    POOL_FLOW_SWITCH_INSTALLED  FLOW_POOL     PIPE_PROVE_POOL FLOW_PROVE  |
```

`[D102 = K2] AND [D521 = K1] AND NOT X25`

- → TMR T33 D503

```
LD= D102 K2
AND= D521 K1
ANI X25
TMR T33 D503
```

### Rung 125 — pool: pipe flow lost while water moves elsewhere

```text
|                                                X25         M160                   T34             |
|---[= D102 K3]----------[= D521 K1]-------------|/|---------| |---------------[TMR T34 D504]-------|
|   STATE_POOL    POOL_FLOW_SWITCH_INSTALLED  FLOW_POOL  WATER_MOVING     PIPE_LOSS_POOL FLOW_LOSS  |
```

`[D102 = K3] AND [D521 = K1] AND NOT X25 AND M160`

- → TMR T34 D504

```
LD= D102 K3
AND= D521 K1
ANI X25
AND M160
TMR T34 D504
```

### Rung 126 — fault 11: Pool pipe no flow

```text
|         T33           M157                                       M211    |
|-+-------| |------------| |-----+---------------------------------(S)-----|
| | PIPE_PROVE_POOL  FLOW_PROVEN |                               FAULT_11  |
| |      T34                     |                                         |
| +------| |---------------------+                                         |
|   PIPE_LOSS_POOL                                                         |
```

`(T33 AND M157) OR T34`

- → SET M211

```
LD T33
AND M157
OR T34
SET M211
```

### Rung 127 — fault 11: condition still present

```text
|         T33                                                  M251        |
|-+-------| |-------+------------------------------------------( )---------|
| | PIPE_PROVE_POOL |                                    FAULT_11_PRESENT  |
| |      T34        |                                                      |
| +------| |--------+                                                      |
|   PIPE_LOSS_POOL                                                         |
```

`T33 OR T34`

- → OUT M251

```
LD T33
OR T34
OUT M251
```

### Rung 128 — fault 11: cleared by reset

```text
|      M20            M251                                         M211    |
|------| |------------|/|------------------------------------------(R)-----|
|  RESET_PULSE  FAULT_11_PRESENT                                 FAULT_11  |
```

`M20 AND NOT M251`

- → RST M211

```
LD M20
ANI M251
RST M211
```

### Rung 129 — pool: zone fault latched

```text
|     M211                                                     M127        |
|-+---| |----+--------------------------------------------------( )--------|
|   FAULT_11                                              ZONE_FAULT_POOL  |
```

`M211`

- → OUT M127

```
LD M211
OUT M127
```

### Rung 130 — pool: request allowed now

```text
|    M120     M0       M4          M141            M127             M124     |
|----| |------| |------|/|----------|/|-------------|/|--------------( )-----|
|  REQ_POOL  AUTO   HARD_STOP  ZONES_BLOCKED  ZONE_FAULT_POOL     WANT_POOL  |
```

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

### Rung 131 — pool: flow proof

```text
|                                  X25                                           M122     |
|-+--------[= D521 K1]-------------| |-----------------------------------+-------( )------|
| | POOL_FLOW_SWITCH_INSTALLED  FLOW_POOL                                |    PROOF_POOL  |
| |                                                            X24       |                |
| +--------[= D521 K0]-----------------[= D522 K1]-------------| |-------+                |
| | POOL_FLOW_SWITCH_INSTALLED  PUMP_FLOW_SWITCH_INSTALLED  FLOW_PUMP    |                |
| |                                                             M154     |                |
| +--------[= D521 K0]-----------------[= D522 K0]--------------| |------+                |
|   POOL_FLOW_SWITCH_INSTALLED  PUMP_FLOW_SWITCH_INSTALLED  PUMP_RUNNING                  |
```

`([D521 = K1] AND X25) OR ([D521 = K0] AND [D522 = K1] AND X24) OR ([D521 = K0] AND [D522 = K0] AND M154)`

- → OUT M122

```
LD= D521 K1
AND X25
LD= D521 K0
AND= D522 K1
AND X24
ORB
LD= D521 K0
AND= D522 K0
AND M154
ORB
OUT M122
```

### Rung 132 — pool: IDLE -> OPENING

```text
|                   M124                                       D102        |
|---[= D102 K0]------| |-----------------------------------[MOV K1 D102]---|
|   STATE_POOL    WANT_POOL                                 STATE_POOL     |
```

`[D102 = K0] AND M124`

- → MOV K1 D102

```
LD= D102 K0
AND M124
MOV K1 D102
```

### Rung 133 — pool: OPENING -> PROVING (valve open, pump running)

```text
|                      M121           M154                     D102        |
|---[= D102 K1]--------| |------------| |------------------[MOV K2 D102]---|
|   STATE_POOL    VALVE_EST_POOL  PUMP_RUNNING              STATE_POOL     |
```

`[D102 = K1] AND M121 AND M154`

- → MOV K2 D102

```
LD= D102 K1
AND M121
AND M154
MOV K2 D102
```

### Rung 134 — pool: PROVING -> FILLING

```text
|                    M122                                      D102        |
|---[= D102 K2]------| |-----------------------------------[MOV K3 D102]---|
|   STATE_POOL    PROOF_POOL                                STATE_POOL     |
```

`[D102 = K2] AND M122`

- → MOV K3 D102

```
LD= D102 K2
AND M122
MOV K3 D102
```

### Rung 135 — pool: request gone -> CLOSING

```text
|                     M124                                     D102        |
|-+--[= D102 K1]--+----|/|---------------------------------[MOV K4 D102]---|
| |  STATE_POOL   | WANT_POOL                               STATE_POOL     |
| |               |                                                        |
| +--[= D102 K2]--+                                                        |
| |  STATE_POOL   |                                                        |
| |               |                                                        |
| +--[= D102 K3]--+                                                        |
|    STATE_POOL                                                            |
```

`([D102 = K1] OR [D102 = K2] OR [D102 = K3]) AND NOT M124`

- → MOV K4 D102

```
LD= D102 K1
OR= D102 K2
OR= D102 K3
ANI M124
MOV K4 D102
```

### Rung 136 — pool: request back while closing

```text
|                   M124                                       D102        |
|---[= D102 K4]------| |-----------------------------------[MOV K1 D102]---|
|   STATE_POOL    WANT_POOL                                 STATE_POOL     |
```

`[D102 = K4] AND M124`

- → MOV K1 D102

```
LD= D102 K4
AND M124
MOV K1 D102
```

### Rung 137 — pool: another valve stays open, or pump stopped for the close delay and the contactor really open (or welded fault holds the pool valve open)

```text
|     M105                                                      M126       |
|-+---| |--------------------------------------------+-----------( )-------|
| | KEEP_IRR                                         |      CLOSE_OK_POOL  |
| |   M115                                           |                     |
| +----| |-------------------------------------------+                     |
| | KEEP_HOME                                        |                     |
| |  M153             M152                 X23       |                     |
| +---|/|-------------| |-----------+------|/|------++                     |
|   PUMP_ON  PUMP_STOPPED_FOR_CLOSE | CONTACTOR_AUX |                      |
|                                   |  M204         |                      |
|                                   +---| |---------+                      |
|                                     FAULT_4                              |
```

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

### Rung 138 — pool: CLOSING -> IDLE

```text
|                     M126            M127                     D102        |
|---[= D102 K4]--------| |-------------|/|-----------------[MOV K0 D102]---|
|   STATE_POOL    CLOSE_OK_POOL  ZONE_FAULT_POOL            STATE_POOL     |
```

`[D102 = K4] AND M126 AND NOT M127`

- → MOV K0 D102

```
LD= D102 K4
AND M126
ANI M127
MOV K0 D102
```

### Rung 139 — pool: CLOSING -> FAULT

```text
|                     M126            M127                     D102        |
|---[= D102 K4]--------| |-------------| |-----------------[MOV K9 D102]---|
|   STATE_POOL    CLOSE_OK_POOL  ZONE_FAULT_POOL            STATE_POOL     |
```

`[D102 = K4] AND M126 AND M127`

- → MOV K9 D102

```
LD= D102 K4
AND M126
AND M127
MOV K9 D102
```

### Rung 140 — pool: fault cleared by reset -> IDLE

```text
|                      M127                                    D102        |
|---[= D102 K9]---------|/|--------------------------------[MOV K0 D102]---|
|   STATE_POOL    ZONE_FAULT_POOL                           STATE_POOL     |
```

`[D102 = K9] AND NOT M127`

- → MOV K0 D102

```
LD= D102 K9
ANI M127
MOV K0 D102
```

### Rung 141 — pool: valve command

```text
|                                                               M13        |
|-+--[= D102 K1]--+---------------------------------------------( )--------|
| |  STATE_POOL   |                                        CMD_VALVE_POOL  |
| |               |                                                        |
| +--[= D102 K2]--+                                                        |
| |  STATE_POOL   |                                                        |
| |               |                                                        |
| +--[= D102 K3]--+                                                        |
| |  STATE_POOL   |                                                        |
| |               |                                                        |
| +--[= D102 K4]--+                                                        |
|    STATE_POOL                                                            |
```

`[D102 = K1] OR [D102 = K2] OR [D102 = K3] OR [D102 = K4]`

- → OUT M13

```
LD= D102 K1
OR= D102 K2
OR= D102 K3
OR= D102 K4
OUT M13
```

### Rung 142 — pool: valve-open delay

```text
|       M13                                             T32                |
|-------| |---------------------------------------[TMR T32 D501]-----------|
|  CMD_VALVE_POOL                         VALVE_EST_POOL VALVE_OPEN_DELAY  |
```

`M13`

- → TMR T32 D501

```
LD M13
TMR T32 D501
```

### Rung 143 — pool: valve established

```text
|       T32                                                     M121       |
|-------| |-----------------------------------------------------( )--------|
|  VALVE_EST_POOL                                          VALVE_EST_POOL  |
```

`T32`

- → OUT M121

```
LD T32
OUT M121
```

### Rung 144 — pool: valve established and staying open

```text
|       M121                                                      M125     |
|-------| |-------+--[= D102 K1]--+--------------------------------( )-----|
|  VALVE_EST_POOL |  STATE_POOL   |                             KEEP_POOL  |
|                 |               |                                        |
|                 +--[= D102 K2]--+                                        |
|                 |  STATE_POOL   |                                        |
|                 |               |                                        |
|                 +--[= D102 K3]--+                                        |
|                    STATE_POOL                                            |
```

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

### Rung 145 — contactor should have closed

```text
|    M10          X23        X3      X22                    T42               |
|----| |----------|/|--------| |-----|/|---------------[TMR T42 D505]---------|
|  CMD_PUMP  CONTACTOR_AUX  MAINS  OVERLOAD     CONTACTOR CONTACTOR_FEEDBACK  |
```

`M10 AND NOT X23 AND X3 AND NOT X22`

- → TMR T42 D505

```
LD M10
ANI X23
AND X3
ANI X22
TMR T42 D505
```

### Rung 146 — fault 3: Contactor did not close

```text
|     T42                                                          M203    |
|-----| |-----------------------------------------------------------(S)----|
|  CONTACTOR                                                      FAULT_3  |
```

`T42`

- → SET M203

```
LD T42
SET M203
```

### Rung 147 — fault 3: condition still present

```text
|     T42                                                      M243        |
|-----| |-------------------------------------------------------( )--------|
|  CONTACTOR                                              FAULT_3_PRESENT  |
```

`T42`

- → OUT M243

```
LD T42
OUT M243
```

### Rung 148 — fault 3: cleared by reset

```text
|      M20           M243                                          M203    |
|------| |------------|/|-------------------------------------------(R)----|
|  RESET_PULSE  FAULT_3_PRESENT                                   FAULT_3  |
```

`M20 AND NOT M243`

- → RST M203

```
LD M20
ANI M243
RST M203
```

### Rung 149 — contactor closed with coil off (not in MANUAL)

```text
|    M0       M10          X23                                T43          |
|-+--| |--+---|/|----------| |--------------------------[TMR T43 D506]-----|
| | AUTO  | CMD_PUMP  CONTACTOR_AUX                   WELDED WELDED_CHECK  |
| |  M2   |                                                                |
| +--| |--+                                                                |
|    OFF                                                                   |
```

`(M0 OR M2) AND NOT M10 AND X23`

- → TMR T43 D506

```
LD M0
OR M2
ANI M10
AND X23
TMR T43 D506
```

### Rung 150 — fault 4: Contactor welded

```text
|   T43                                                            M204    |
|---| |-------------------------------------------------------------(S)----|
|  WELDED                                                         FAULT_4  |
```

`T43`

- → SET M204

```
LD T43
SET M204
```

### Rung 151 — fault 4: condition still present

```text
|   T43                                                        M244        |
|---| |---------------------------------------------------------( )--------|
|  WELDED                                                 FAULT_4_PRESENT  |
```

`T43`

- → OUT M244

```
LD T43
OUT M244
```

### Rung 152 — fault 4: cleared by reset

```text
|      M20           M244                                          M204    |
|------| |------------|/|-------------------------------------------(R)----|
|  RESET_PULSE  FAULT_4_PRESENT                                   FAULT_4  |
```

`M20 AND NOT M244`

- → RST M204

```
LD M20
ANI M244
RST M204
```

### Rung 153 — faults that block the pump (codes 1–6)

```text
|    M201                                                         M24      |
|-+---| |---+-----------------------------------------------------( )------|
| | FAULT_1 |                                                  PUMP_BLOCK  |
| |  M202   |                                                              |
| +---| |---+                                                              |
| | FAULT_2 |                                                              |
| |  M203   |                                                              |
| +---| |---+                                                              |
| | FAULT_3 |                                                              |
| |  M204   |                                                              |
| +---| |---+                                                              |
| | FAULT_4 |                                                              |
| |  M205   |                                                              |
| +---| |---+                                                              |
| | FAULT_5 |                                                              |
| |  M206   |                                                              |
| +---| |---+                                                              |
|   FAULT_6                                                                |
```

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

### Rung 154 — pump needed: a zone proving/filling, or opening with its valve established

```text
|                                                                  M150    |
|-++--[= D100 K2]--+----------------+------------------------------( )-----|
| ||   STATE_IRR   |                |                            PUMP_REQ  |
| ||               |                |                                      |
| |+--[= D100 K3]--+                |                                      |
| |    STATE_IRR                    |                                      |
| |                     M101        |                                      |
| +--[= D100 K1]--+------| |------+-+                                      |
| |   STATE_IRR   | VALVE_EST_IRR | |                                      |
| |               |  M153         | |                                      |
| |               +---| |---------+ |                                      |
| |                 PUMP_ON         |                                      |
| |                                 |                                      |
| ++--[= D101 K2]--+----------------+                                      |
| ||  STATE_HOME   |                |                                      |
| ||               |                |                                      |
| |+--[= D101 K3]--+                |                                      |
| |   STATE_HOME                    |                                      |
| |                      M111       |                                      |
| +--[= D101 K1]--+------| |-------++                                      |
| |  STATE_HOME   | VALVE_EST_HOME ||                                      |
| |               |  M153          ||                                      |
| |               +---| |----------+|                                      |
| |                 PUMP_ON         |                                      |
| |                                 |                                      |
| ++--[= D102 K2]--+----------------+                                      |
| ||  STATE_POOL   |                |                                      |
| ||               |                |                                      |
| |+--[= D102 K3]--+                |                                      |
| |   STATE_POOL                    |                                      |
| |                      M121       |                                      |
| +--[= D102 K1]--+------| |-------++                                      |
|    STATE_POOL   | VALVE_EST_POOL |                                       |
|                 |  M153          |                                       |
|                 +---| |----------+                                       |
|                   PUMP_ON                                                |
```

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

### Rung 155 — power-up: no recent starts

```text
|    M8002                                                     D130        |
|-----| |----------------------------------------------+--[MOV K60 D130]---|
|  FIRST_SCAN                                          |   START_AGE_0     |
|                                                      |       D131        |
|                                                      +--[MOV K60 D131]---|
|                                                      |   START_AGE_1     |
|                                                      |       D132        |
|                                                      +--[MOV K60 D132]---|
|                                                      |   START_AGE_2     |
|                                                      |       D133        |
|                                                      +--[MOV K60 D133]---|
|                                                      |   START_AGE_3     |
|                                                      |       D134        |
|                                                      +--[MOV K60 D134]---|
|                                                      |   START_AGE_4     |
|                                                      |       D135        |
|                                                      +--[MOV K60 D135]---|
|                                                      |   START_AGE_5     |
|                                                      |       D136        |
|                                                      +--[MOV K60 D136]---|
|                                                      |   START_AGE_6     |
|                                                      |       D137        |
|                                                      +--[MOV K60 D137]---|
|                                                      |   START_AGE_7     |
|                                                      |       D138        |
|                                                      +--[MOV K60 D138]---|
|                                                      |   START_AGE_8     |
|                                                      |       D139        |
|                                                      +--[MOV K60 D139]---|
|                                                          START_AGE_9     |
```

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

### Rung 156 — age start #1

```text
|    M8014                                                       D130      |
|-----|P|-------[< D130 K60]----------------------------------[INC D130]---|
|  CLOCK_1MIN   START_AGE_0                                  START_AGE_0   |
```

`↑M8014 AND [D130 < K60]`

- → INC D130

```
LDP M8014
AND< D130 K60
INC D130
```

### Rung 157 — age start #2

```text
|    M8014                                                       D131      |
|-----|P|-------[< D131 K60]----------------------------------[INC D131]---|
|  CLOCK_1MIN   START_AGE_1                                  START_AGE_1   |
```

`↑M8014 AND [D131 < K60]`

- → INC D131

```
LDP M8014
AND< D131 K60
INC D131
```

### Rung 158 — age start #3

```text
|    M8014                                                       D132      |
|-----|P|-------[< D132 K60]----------------------------------[INC D132]---|
|  CLOCK_1MIN   START_AGE_2                                  START_AGE_2   |
```

`↑M8014 AND [D132 < K60]`

- → INC D132

```
LDP M8014
AND< D132 K60
INC D132
```

### Rung 159 — age start #4

```text
|    M8014                                                       D133      |
|-----|P|-------[< D133 K60]----------------------------------[INC D133]---|
|  CLOCK_1MIN   START_AGE_3                                  START_AGE_3   |
```

`↑M8014 AND [D133 < K60]`

- → INC D133

```
LDP M8014
AND< D133 K60
INC D133
```

### Rung 160 — age start #5

```text
|    M8014                                                       D134      |
|-----|P|-------[< D134 K60]----------------------------------[INC D134]---|
|  CLOCK_1MIN   START_AGE_4                                  START_AGE_4   |
```

`↑M8014 AND [D134 < K60]`

- → INC D134

```
LDP M8014
AND< D134 K60
INC D134
```

### Rung 161 — age start #6

```text
|    M8014                                                       D135      |
|-----|P|-------[< D135 K60]----------------------------------[INC D135]---|
|  CLOCK_1MIN   START_AGE_5                                  START_AGE_5   |
```

`↑M8014 AND [D135 < K60]`

- → INC D135

```
LDP M8014
AND< D135 K60
INC D135
```

### Rung 162 — age start #7

```text
|    M8014                                                       D136      |
|-----|P|-------[< D136 K60]----------------------------------[INC D136]---|
|  CLOCK_1MIN   START_AGE_6                                  START_AGE_6   |
```

`↑M8014 AND [D136 < K60]`

- → INC D136

```
LDP M8014
AND< D136 K60
INC D136
```

### Rung 163 — age start #8

```text
|    M8014                                                       D137      |
|-----|P|-------[< D137 K60]----------------------------------[INC D137]---|
|  CLOCK_1MIN   START_AGE_7                                  START_AGE_7   |
```

`↑M8014 AND [D137 < K60]`

- → INC D137

```
LDP M8014
AND< D137 K60
INC D137
```

### Rung 164 — age start #9

```text
|    M8014                                                       D138      |
|-----|P|-------[< D138 K60]----------------------------------[INC D138]---|
|  CLOCK_1MIN   START_AGE_8                                  START_AGE_8   |
```

`↑M8014 AND [D138 < K60]`

- → INC D138

```
LDP M8014
AND< D138 K60
INC D138
```

### Rung 165 — age start #10

```text
|    M8014                                                       D139      |
|-----|P|-------[< D139 K60]----------------------------------[INC D139]---|
|  CLOCK_1MIN   START_AGE_9                                  START_AGE_9   |
```

`↑M8014 AND [D139 < K60]`

- → INC D139

```
LDP M8014
AND< D139 K60
INC D139
```

### Rung 166 — count starts in the last hour

```text
|  M8000                                                       D140        |
|---| |---------------------------------------------------[MOV K0 D140]----|
|  ALWAYS                                                STARTS_LAST_HOUR  |
```

`M8000`

- → MOV K0 D140

```
LD M8000
MOV K0 D140
```

### Rung 167 — start #1 within the hour

```text
|                                                              D140        |
|---[< D130 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_0                                          STARTS_LAST_HOUR  |
```

`[D130 < K60]`

- → INC D140

```
LD< D130 K60
INC D140
```

### Rung 168 — start #2 within the hour

```text
|                                                              D140        |
|---[< D131 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_1                                          STARTS_LAST_HOUR  |
```

`[D131 < K60]`

- → INC D140

```
LD< D131 K60
INC D140
```

### Rung 169 — start #3 within the hour

```text
|                                                              D140        |
|---[< D132 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_2                                          STARTS_LAST_HOUR  |
```

`[D132 < K60]`

- → INC D140

```
LD< D132 K60
INC D140
```

### Rung 170 — start #4 within the hour

```text
|                                                              D140        |
|---[< D133 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_3                                          STARTS_LAST_HOUR  |
```

`[D133 < K60]`

- → INC D140

```
LD< D133 K60
INC D140
```

### Rung 171 — start #5 within the hour

```text
|                                                              D140        |
|---[< D134 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_4                                          STARTS_LAST_HOUR  |
```

`[D134 < K60]`

- → INC D140

```
LD< D134 K60
INC D140
```

### Rung 172 — start #6 within the hour

```text
|                                                              D140        |
|---[< D135 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_5                                          STARTS_LAST_HOUR  |
```

`[D135 < K60]`

- → INC D140

```
LD< D135 K60
INC D140
```

### Rung 173 — start #7 within the hour

```text
|                                                              D140        |
|---[< D136 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_6                                          STARTS_LAST_HOUR  |
```

`[D136 < K60]`

- → INC D140

```
LD< D136 K60
INC D140
```

### Rung 174 — start #8 within the hour

```text
|                                                              D140        |
|---[< D137 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_7                                          STARTS_LAST_HOUR  |
```

`[D137 < K60]`

- → INC D140

```
LD< D137 K60
INC D140
```

### Rung 175 — start #9 within the hour

```text
|                                                              D140        |
|---[< D138 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_8                                          STARTS_LAST_HOUR  |
```

`[D138 < K60]`

- → INC D140

```
LD< D138 K60
INC D140
```

### Rung 176 — start #10 within the hour

```text
|                                                              D140        |
|---[< D139 K60]--------------------------------------------[INC D140]-----|
|   START_AGE_9                                          STARTS_LAST_HOUR  |
```

`[D139 < K60]`

- → INC D140

```
LD< D139 K60
INC D140
```

### Rung 177 — starts per hour below the limit

```text
|                                                                 M159     |
|-------------[< D140 D509]----------------------------------------( )-----|
|  STARTS_LAST_HOUR MAX_STARTS_PER_HOUR                         STARTS_OK  |
```

`[D140 < D509]`

- → OUT M159

```
LD< D140 D509
OUT M159
```

### Rung 178 — minimum off timer

```text
|    M10                                                       T41         |
|----|/|--------------------------------------------------[TMR T41 D508]---|
|  CMD_PUMP                                              MIN_OFF MIN_OFF   |
```

`NOT M10`

- → TMR T41 D508

```
LDI M10
TMR T41 D508
```

### Rung 179 — minimum off time satisfied

```text
|     T41                                                        M155      |
|-+---| |----+----------------------------------------------------( )------|
| | MIN_OFF  |                                                OFF_TIME_OK  |
| |   M156   |                                                             |
| +---|/|----+                                                             |
|   EVER_RAN                                                               |
```

`T41 OR NOT M156`

- → OUT M155

```
LD T41
ORI M156
OUT M155
```

### Rung 180 — start permitted

```text
|   M0         M5          M24         M4         M155        M159          M151    |
|---| |-------| |----------|/|---------|/|---------| |---------| |----------( )-----|
|  AUTO   MAINS_STABLE  PUMP_BLOCK  HARD_STOP  OFF_TIME_OK  STARTS_OK     START_OK  |
```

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

### Rung 181 — pump OFF -> STARTING (record the start)

```text
|                   M150      M151                         D139            |
|---[= D103 K0]-----| |-------| |---------------+-----[MOV D138 D139]------|
|   STATE_PUMP    PUMP_REQ  START_OK            | START_AGE_8 START_AGE_9  |
|                                               |          D138            |
|                                               +-----[MOV D137 D138]------|
|                                               | START_AGE_7 START_AGE_8  |
|                                               |          D137            |
|                                               +-----[MOV D136 D137]------|
|                                               | START_AGE_6 START_AGE_7  |
|                                               |          D136            |
|                                               +-----[MOV D135 D136]------|
|                                               | START_AGE_5 START_AGE_6  |
|                                               |          D135            |
|                                               +-----[MOV D134 D135]------|
|                                               | START_AGE_4 START_AGE_5  |
|                                               |          D134            |
|                                               +-----[MOV D133 D134]------|
|                                               | START_AGE_3 START_AGE_4  |
|                                               |          D133            |
|                                               +-----[MOV D132 D133]------|
|                                               | START_AGE_2 START_AGE_3  |
|                                               |          D132            |
|                                               +-----[MOV D131 D132]------|
|                                               | START_AGE_1 START_AGE_2  |
|                                               |          D131            |
|                                               +-----[MOV D130 D131]------|
|                                               | START_AGE_0 START_AGE_1  |
|                                               |              D130        |
|                                               +----------[MOV K0 D130]---|
|                                               |           START_AGE_0    |
|                                               |                  M156    |
|                                               +------------------(S)-----|
|                                               |                EVER_RAN  |
|                                               |              D103        |
|                                               +----------[MOV K1 D103]---|
|                                                           STATE_PUMP     |
```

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

### Rung 182 — pump STARTING -> RUNNING

```text
|                      X23                                     D103        |
|---[= D103 K1]--------| |---------------------------------[MOV K2 D103]---|
|   STATE_PUMP    CONTACTOR_AUX                             STATE_PUMP     |
```

`[D103 = K1] AND X23`

- → MOV K2 D103

```
LD= D103 K1
AND X23
MOV K2 D103
```

### Rung 183 — pump stop: no request or not AUTO

```text
|                      M150                                    D103        |
|-+--[= D103 K1]--++---|/|----+----------------------------[MOV K0 D103]---|
| |  STATE_PUMP   || PUMP_REQ |                             STATE_PUMP     |
| |               ||  M0      |                                            |
| +--[= D103 K2]--++--|/|-----+                                            |
|    STATE_PUMP      AUTO                                                  |
```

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

### Rung 184 — blocking fault -> LOCKOUT

```text
|     M24                                                      D103        |
|-----| |-------[<> D103 K9]-------------------------------[MOV K9 D103]---|
|  PUMP_BLOCK    STATE_PUMP                                 STATE_PUMP     |
```

`M24 AND [D103 <> K9]`

- → MOV K9 D103

```
LD M24
AND<> D103 K9
MOV K9 D103
```

### Rung 185 — LOCKOUT cleared by reset -> OFF

```text
|                    M24                                       D103        |
|---[= D103 K9]------|/|-----------------------------------[MOV K0 D103]---|
|   STATE_PUMP    PUMP_BLOCK                                STATE_PUMP     |
```

`[D103 = K9] AND NOT M24`

- → MOV K0 D103

```
LD= D103 K9
ANI M24
MOV K0 D103
```

### Rung 186 — pump flow proven

```text
|                     M160                                       M157      |
|---[= D103 K2]-------| |-----------------------------------------(S)------|
|   STATE_PUMP    WATER_MOVING                                FLOW_PROVEN  |
```

`[D103 = K2] AND M160`

- → SET M157

```
LD= D103 K2
AND M160
SET M157
```

### Rung 187 — flow proof resets when not running or when no switch can see the water

```text
|                                                                M157      |
|-+--[<> D103 K2]--+----------------------------------------------(R)------|
| |   STATE_PUMP   |                                          FLOW_PROVEN  |
| |    M161        |                                                       |
| +----|/|---------+                                                       |
|   FLOW_CHECK                                                             |
```

`[D103 <> K2] OR NOT M161`

- → RST M157

```
LD<> D103 K2
ORI M161
RST M157
```

### Rung 188 — pump flow must appear

```text
|                    M161        M157                        T44           |
|---[= D103 K2]------| |----------|/|------------------[TMR T44 D503]------|
|   STATE_PUMP    FLOW_CHECK  FLOW_PROVEN           FLOW_PROVE FLOW_PROVE  |
```

`[D103 = K2] AND M161 AND NOT M157`

- → TMR T44 D503

```
LD= D103 K2
AND M161
ANI M157
TMR T44 D503
```

### Rung 189 — pump flow lost

```text
|                    M161        M157          M160                 T45          |
|---[= D103 K2]------| |----------| |----------|/|------------[TMR T45 D504]-----|
|   STATE_PUMP    FLOW_CHECK  FLOW_PROVEN  WATER_MOVING     FLOW_LOSS FLOW_LOSS  |
```

`[D103 = K2] AND M161 AND M157 AND NOT M160`

- → TMR T45 D504

```
LD= D103 K2
AND M161
AND M157
ANI M160
TMR T45 D504
```

### Rung 190 — surging: time one flow gap

```text
|                    M161        M157          M160                   T48             |
|---[= D103 K2]------| |----------| |----------|/|---------------[TMR T48 D523]-------|
|   STATE_PUMP    FLOW_CHECK  FLOW_PROVEN  WATER_MOVING     SURGE_GAP SURGE_GAP_TIME  |
```

`[D103 = K2] AND M161 AND M157 AND NOT M160`

- → TMR T48 D523

```
LD= D103 K2
AND M161
AND M157
ANI M160
TMR T48 D523
```

### Rung 191 — surging: count the gap

```text
|     T48                                                        D112      |
|-----|P|-----------------------------------------------------[INC D112]---|
|  SURGE_GAP                                                  SURGE_GAPS   |
```

`↑T48`

- → INC D112

```
LDP T48
INC D112
```

### Rung 192 — surging: window from the first gap

```text
|                                                          T49             |
|---[> D112 K0]--------------------------------------[TMR T49 D525]--------|
|   SURGE_GAPS                                  SURGE_WINDOW SURGE_WINDOW  |
```

`[D112 > K0]`

- → TMR T49 D525

```
LD> D112 K0
TMR T49 D525
```

### Rung 193 — surging: forget gaps after the window, or when not running / not checking

```text
|       T49                                                    D112        |
|-+-----| |--------+---------------------------------------[MOV K0 D112]---|
| | SURGE_WINDOW   |                                        SURGE_GAPS     |
| |                |                                                       |
| +--[<> D103 K2]--+                                                       |
| |   STATE_PUMP   |                                                       |
| |    M161        |                                                       |
| +----|/|---------+                                                       |
|   FLOW_CHECK                                                             |
```

`T49 OR [D103 <> K2] OR NOT M161`

- → MOV K0 D112

```
LD T49
OR<> D103 K2
ORI M161
MOV K0 D112
```

### Rung 194 — stop cause: no water

```text
|      T44                                                        M162     |
|-+----| |-----+--------------------------------------------------(R)------|
| | FLOW_PROVE |                                               SURGE_STOP  |
| |    T45     |                                                           |
| +----| |-----+                                                           |
|   FLOW_LOSS                                                              |
```

`T44 OR T45`

- → RST M162

```
LD T44
OR T45
RST M162
```

### Rung 195 — stop cause: surging

```text
|                                                                 M162     |
|-------[>= D112 D524]--------------------------------------------(S)------|
|  SURGE_GAPS SURGE_MAX_GAPS                                   SURGE_STOP  |
```

`[D112 >= D524]`

- → SET M162

```
LD>= D112 D524
SET M162
```

### Rung 196 — dry well or surging: stop and wait

```text
|      T44                                                        M158     |
|-+----| |--------------------+-------------------------+----------( )-----|
| | FLOW_PROVE                |                         |       DRY_EVENT  |
| |    T45                    |                         |        D111      |
| +----| |--------------------+                         +-----[INC D111]---|
| | FLOW_LOSS                 |                         |    DRY_RETRIES   |
| |                           |                         |      D103        |
| +------[>= D112 D524]-------+                         +--[MOV K3 D103]---|
|   SURGE_GAPS SURGE_MAX_GAPS                               STATE_PUMP     |
```

`T44 OR T45 OR [D112 >= D524]`

- → OUT M158
- → INC D111
- → MOV K3 D103

```
LD T44
OR T45
OR>= D112 D524
OUT M158
INC D111
MOV K3 D103
```

### Rung 197 — fault 6: Dry well, lockout after retries

```text
|    M158                                                          M206    |
|-----| |-----------[>= D111 D511]----------------------------------(S)----|
|  DRY_EVENT  DRY_RETRIES DRY_MAX_RETRIES                         FAULT_6  |
```

`M158 AND [D111 >= D511]`

- → SET M206

```
LD M158
AND>= D111 D511
SET M206
```

### Rung 198 — fault 6: condition still present

```text
|  M8000                                                       M246        |
|---|/|---------------------------------------------------------( )--------|
|  ALWAYS                                                 FAULT_6_PRESENT  |
```

`NOT M8000`

- → OUT M246

```
LDI M8000
OUT M246
```

### Rung 199 — fault 6: cleared by reset

```text
|      M20           M246                                          M206    |
|------| |------------|/|-------------------------------------------(R)----|
|  RESET_PULSE  FAULT_6_PRESENT                                   FAULT_6  |
```

`M20 AND NOT M246`

- → RST M206

```
LD M20
ANI M246
RST M206
```

### Rung 200 — dry well: too many retries -> LOCKOUT

```text
|    M158                                                      D103        |
|-----| |-----------[>= D111 D511]-------------------------[MOV K9 D103]---|
|  DRY_EVENT  DRY_RETRIES DRY_MAX_RETRIES                   STATE_PUMP     |
```

`M158 AND [D111 >= D511]`

- → MOV K9 D103

```
LD M158
AND>= D111 D511
MOV K9 D103
```

### Rung 201 — dry-well retry delay

```text
|                                                          T46             |
|---[= D103 K3]---------------------------------------[TMR T46 D510]-------|
|   STATE_PUMP                                   DRY_WAIT DRY_RETRY_DELAY  |
```

`[D103 = K3]`

- → TMR T46 D510

```
LD= D103 K3
TMR T46 D510
```

### Rung 202 — dry well: retry allowed

```text
|                   T46                                        D103        |
|---[= D103 K3]-----| |------------------------------------[MOV K0 D103]---|
|   STATE_PUMP    DRY_WAIT                                  STATE_PUMP     |
```

`[D103 = K3] AND T46`

- → MOV K0 D103

```
LD= D103 K3
AND T46
MOV K0 D103
```

### Rung 203 — info 20

```text
|                                                               M220       |
|---[= D103 K3]--------------------------------------------------( )-------|
|   STATE_PUMP                                              INFO_DRY_WAIT  |
```

`[D103 = K3]`

- → OUT M220

```
LD= D103 K3
OUT M220
```

### Rung 204 — info 21

```text
|                    M162                                         M221     |
|---[= D103 K3]------| |------------------------------------------( )------|
|   STATE_PUMP    SURGE_STOP                                   INFO_SURGE  |
```

`[D103 = K3] AND M162`

- → OUT M221

```
LD= D103 K3
AND M162
OUT M221
```

### Rung 205 — good-run timer

```text
|                     M160                                     T47         |
|---[= D103 K2]-------| |--------------------------------[TMR T47 D512]----|
|   STATE_PUMP    WATER_MOVING                          GOOD_RUN GOOD_RUN  |
```

`[D103 = K2] AND M160`

- → TMR T47 D512

```
LD= D103 K2
AND M160
TMR T47 D512
```

### Rung 206 — good run or reset: clear dry-well count

```text
|     T47                                                      D111        |
|-+---| |-------+------------------------------------------[MOV K0 D111]---|
| | GOOD_RUN    |                                           DRY_RETRIES    |
| |     M20     |                                                          |
| +-----| |-----+                                                          |
|   RESET_PULSE                                                            |
```

`T47 OR M20`

- → MOV K0 D111

```
LD T47
OR M20
MOV K0 D111
```

### Rung 207 — pump command

```text
|                                                                  M153    |
|-+--[= D103 K1]--+--------------------------------------------+----( )----|
| |  STATE_PUMP   |                                            |  PUMP_ON  |
| |               |                                            |   M10     |
| +--[= D103 K2]--+                                            +---( )-----|
|    STATE_PUMP                                                  CMD_PUMP  |
```

`[D103 = K1] OR [D103 = K2]`

- → OUT M153
- → OUT M10

```
LD= D103 K1
OR= D103 K2
OUT M153
OUT M10
```

### Rung 208 — pump running

```text
|                                                                M154      |
|---[= D103 K2]--------------------------------------------------( )-------|
|   STATE_PUMP                                               PUMP_RUNNING  |
```

`[D103 = K2]`

- → OUT M154

```
LD= D103 K2
OUT M154
```

### Rung 209 — pump unavailable: zones close and wait

```text
|                                                               M141       |
|-++--[= D103 K3]--++--------------------------------------------( )-------|
| ||  STATE_PUMP   ||                                       ZONES_BLOCKED  |
| ||               ||                                                      |
| |+--[= D103 K9]--+|                                                      |
| |   STATE_PUMP    |                                                      |
| |    M24          |                                                      |
| +----| |----------+                                                      |
|   PUMP_BLOCK                                                             |
```

`([D103 = K3] OR [D103 = K9]) OR M24`

- → OUT M141

```
LD= D103 K3
OR= D103 K9
OR M24
OUT M141
```

### Rung 210 — pump-off timer

```text
|    M10                                                  T40              |
|----|/|---------------------------------------------[TMR T40 D502]--------|
|  CMD_PUMP                                    PUMP_OFF VALVE_CLOSE_DELAY  |
```

`NOT M10`

- → TMR T40 D502

```
LDI M10
TMR T40 D502
```

### Rung 211 — pump off for the valve-close delay

```text
|    T40                                                    M152           |
|----| |----------------------------------------------------( )------------|
|  PUMP_OFF                                        PUMP_STOPPED_FOR_CLOSE  |
```

`T40`

- → OUT M152

```
LD T40
OUT M152
```

### Rung 212 — hard stop: every state to 0

```text
|     M4                                                       D100        |
|-----| |-----------------------------------------------+--[MOV K0 D100]---|
|  HARD_STOP                                            |    STATE_IRR     |
|                                                       |      D101        |
|                                                       +--[MOV K0 D101]---|
|                                                       |   STATE_HOME     |
|                                                       |      D102        |
|                                                       +--[MOV K0 D102]---|
|                                                       |   STATE_POOL     |
|                                                       |      D103        |
|                                                       +--[MOV K0 D103]---|
|                                                           STATE_PUMP     |
```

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

### Rung 213 — reset: silence and acknowledge

```text
|      M20                                                          M22    |
|------| |-------------------------------------------------------+--(R)----|
|  RESET_PULSE                                                   | BUZZER  |
|                                                                |   M21   |
|                                                                +---(R)---|
|                                                                   UNACK  |
```

`M20`

- → RST M22
- → RST M21

```
LD M20
RST M22
RST M21
```

### Rung 214 — new fault 1: alarm

```text
|   M201                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_1                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M201`

- → SET M22
- → SET M21

```
LDP M201
SET M22
SET M21
```

### Rung 215 — new fault 2: alarm

```text
|   M202                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_2                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M202`

- → SET M22
- → SET M21

```
LDP M202
SET M22
SET M21
```

### Rung 216 — new fault 3: alarm

```text
|   M203                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_3                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M203`

- → SET M22
- → SET M21

```
LDP M203
SET M22
SET M21
```

### Rung 217 — new fault 4: alarm

```text
|   M204                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_4                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M204`

- → SET M22
- → SET M21

```
LDP M204
SET M22
SET M21
```

### Rung 218 — new fault 5: alarm

```text
|   M205                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_5                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M205`

- → SET M22
- → SET M21

```
LDP M205
SET M22
SET M21
```

### Rung 219 — new fault 6: alarm

```text
|   M206                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_6                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M206`

- → SET M22
- → SET M21

```
LDP M206
SET M22
SET M21
```

### Rung 220 — new fault 7: alarm

```text
|   M207                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_7                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M207`

- → SET M22
- → SET M21

```
LDP M207
SET M22
SET M21
```

### Rung 221 — new fault 8: alarm

```text
|   M208                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_8                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M208`

- → SET M22
- → SET M21

```
LDP M208
SET M22
SET M21
```

### Rung 222 — new fault 9: alarm

```text
|   M209                                                            M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_9                                                       | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M209`

- → SET M22
- → SET M21

```
LDP M209
SET M22
SET M21
```

### Rung 223 — new fault 10: alarm

```text
|    M210                                                           M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_10                                                      | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M210`

- → SET M22
- → SET M21

```
LDP M210
SET M22
SET M21
```

### Rung 224 — new fault 11: alarm

```text
|    M211                                                           M22    |
|----|P|---------------------------------------------------------+--(S)----|
|  FAULT_11                                                      | BUZZER  |
|                                                                |   M21   |
|                                                                +---(S)---|
|                                                                   UNACK  |
```

`↑M211`

- → SET M22
- → SET M21

```
LDP M211
SET M22
SET M21
```

### Rung 225 — any fault

```text
|    M201                                                          M23     |
|-+---| |----+-----------------------------------------------------( )-----|
| | FAULT_1  |                                                  ANY_FAULT  |
| |  M202    |                                                             |
| +---| |----+                                                             |
| | FAULT_2  |                                                             |
| |  M203    |                                                             |
| +---| |----+                                                             |
| | FAULT_3  |                                                             |
| |  M204    |                                                             |
| +---| |----+                                                             |
| | FAULT_4  |                                                             |
| |  M205    |                                                             |
| +---| |----+                                                             |
| | FAULT_5  |                                                             |
| |  M206    |                                                             |
| +---| |----+                                                             |
| | FAULT_6  |                                                             |
| |  M207    |                                                             |
| +---| |----+                                                             |
| | FAULT_7  |                                                             |
| |  M208    |                                                             |
| +---| |----+                                                             |
| | FAULT_8  |                                                             |
| |  M209    |                                                             |
| +---| |----+                                                             |
| | FAULT_9  |                                                             |
| |   M210   |                                                             |
| +---| |----+                                                             |
| | FAULT_10 |                                                             |
| |   M211   |                                                             |
| +---| |----+                                                             |
|   FAULT_11                                                               |
```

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

### Rung 226 — fault code: none

```text
|  M8000                                                       D110        |
|---| |----------------------------------------------------[MOV K0 D110]---|
|  ALWAYS                                                   FAULT_CODE     |
```

`M8000`

- → MOV K0 D110

```
LD M8000
MOV K0 D110
```

### Rung 227 — fault code: info 20

```text
|      M220                                                    D110        |
|-------| |-----------------------------------------------[MOV K20 D110]---|
|  INFO_DRY_WAIT                                            FAULT_CODE     |
```

`M220`

- → MOV K20 D110

```
LD M220
MOV K20 D110
```

### Rung 228 — fault code: info 21

```text
|     M221                                                     D110        |
|-----| |-------------------------------------------------[MOV K21 D110]---|
|  INFO_SURGE                                               FAULT_CODE     |
```

`M221`

- → MOV K21 D110

```
LD M221
MOV K21 D110
```

### Rung 229 — fault code 11 (lower codes overwrite)

```text
|    M211                                                      D110        |
|----| |--------------------------------------------------[MOV K11 D110]---|
|  FAULT_11                                                 FAULT_CODE     |
```

`M211`

- → MOV K11 D110

```
LD M211
MOV K11 D110
```

### Rung 230 — fault code 10 (lower codes overwrite)

```text
|    M210                                                      D110        |
|----| |--------------------------------------------------[MOV K10 D110]---|
|  FAULT_10                                                 FAULT_CODE     |
```

`M210`

- → MOV K10 D110

```
LD M210
MOV K10 D110
```

### Rung 231 — fault code 9 (lower codes overwrite)

```text
|   M209                                                       D110        |
|----| |---------------------------------------------------[MOV K9 D110]---|
|  FAULT_9                                                  FAULT_CODE     |
```

`M209`

- → MOV K9 D110

```
LD M209
MOV K9 D110
```

### Rung 232 — fault code 8 (lower codes overwrite)

```text
|   M208                                                       D110        |
|----| |---------------------------------------------------[MOV K8 D110]---|
|  FAULT_8                                                  FAULT_CODE     |
```

`M208`

- → MOV K8 D110

```
LD M208
MOV K8 D110
```

### Rung 233 — fault code 7 (lower codes overwrite)

```text
|   M207                                                       D110        |
|----| |---------------------------------------------------[MOV K7 D110]---|
|  FAULT_7                                                  FAULT_CODE     |
```

`M207`

- → MOV K7 D110

```
LD M207
MOV K7 D110
```

### Rung 234 — fault code 6 (lower codes overwrite)

```text
|   M206                                                       D110        |
|----| |---------------------------------------------------[MOV K6 D110]---|
|  FAULT_6                                                  FAULT_CODE     |
```

`M206`

- → MOV K6 D110

```
LD M206
MOV K6 D110
```

### Rung 235 — fault code 5 (lower codes overwrite)

```text
|   M205                                                       D110        |
|----| |---------------------------------------------------[MOV K5 D110]---|
|  FAULT_5                                                  FAULT_CODE     |
```

`M205`

- → MOV K5 D110

```
LD M205
MOV K5 D110
```

### Rung 236 — fault code 4 (lower codes overwrite)

```text
|   M204                                                       D110        |
|----| |---------------------------------------------------[MOV K4 D110]---|
|  FAULT_4                                                  FAULT_CODE     |
```

`M204`

- → MOV K4 D110

```
LD M204
MOV K4 D110
```

### Rung 237 — fault code 3 (lower codes overwrite)

```text
|   M203                                                       D110        |
|----| |---------------------------------------------------[MOV K3 D110]---|
|  FAULT_3                                                  FAULT_CODE     |
```

`M203`

- → MOV K3 D110

```
LD M203
MOV K3 D110
```

### Rung 238 — fault code 2 (lower codes overwrite)

```text
|   M202                                                       D110        |
|----| |---------------------------------------------------[MOV K2 D110]---|
|  FAULT_2                                                  FAULT_CODE     |
```

`M202`

- → MOV K2 D110

```
LD M202
MOV K2 D110
```

### Rung 239 — fault code 1 (lower codes overwrite)

```text
|   M201                                                       D110        |
|----| |---------------------------------------------------[MOV K1 D110]---|
|  FAULT_1                                                  FAULT_CODE     |
```

`M201`

- → MOV K1 D110

```
LD M201
MOV K1 D110
```

### Rung 240 — slow blink timer, 4 s period

```text
|   T1                                                           T1        |
|---|/|-----------------------------------------------------[TMR T1 K40]---|
|  BLINK                                                       BLINK       |
```

`NOT T1`

- → TMR T1 K40

```
LDI T1
TMR T1 K40
```

### Rung 241 — fault light: fast flash unacked, steady acked, slow blink info 20

```text
|      M23      M21    M8013                                         M25   |
|-+----| |------| |-----| |----------------+-------------------------( )---|
| | ANY_FAULT  UNACK  CLOCK_1S             |                        LIGHT  |
| |    M23      M21                        |                               |
| +----| |------|/|------------------------+                               |
| | ANY_FAULT  UNACK                       |                               |
| |    M23         M220                    |                               |
| +----|/|----------| |--------[< T1 K20]--+                               |
|   ANY_FAULT  INFO_DRY_WAIT     BLINK                                     |
```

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

### Rung 242 — output: contactor

```text
|    M10        M4                                                 Y0      |
|----| |--------|/|------------------------------------------------( )-----|
|  CMD_PUMP  HARD_STOP                                          CONTACTOR  |
```

`M10 AND NOT M4`

- → OUT Y0

```
LD M10
ANI M4
OUT Y0
```

### Rung 243 — output: irrigation valve

```text
|       M11          M4                                            Y1      |
|-------| |----------|/|-------------------------------------------( )-----|
|  CMD_VALVE_IRR  HARD_STOP                                     VALVE_IRR  |
```

`M11 AND NOT M4`

- → OUT Y1

```
LD M11
ANI M4
OUT Y1
```

### Rung 244 — output: home valve

```text
|       M12           M4                                           Y2      |
|-------| |-----------|/|-----------------------------------------( )------|
|  CMD_VALVE_HOME  HARD_STOP                                   VALVE_HOME  |
```

`M12 AND NOT M4`

- → OUT Y2

```
LD M12
ANI M4
OUT Y2
```

### Rung 245 — output: pool valve (also forced open by a welded contactor)

```text
|        M13           M4                                          Y3      |
|-+------| |-----------|/|----+-----------------------------------( )------|
| | CMD_VALVE_POOL  HARD_STOP |                                VALVE_POOL  |
| |  M204      M1             |                                            |
| +---| |-----|/|-------------+                                            |
|   FAULT_4  MANUAL                                                        |
```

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

### Rung 246 — output: buzzer

```text
|   M22                                                              Y4    |
|---| |-------------------------------------------------------------( )----|
|  BUZZER                                                          BUZZER  |
```

`M22`

- → OUT Y4

```
LD M22
OUT Y4
```

### Rung 247 — output: fault light

```text
|   M25                                                           Y5       |
|---| |-----------------------------------------------------------( )------|
|  LIGHT                                                      FAULT_LIGHT  |
```

`M25`

- → OUT Y5

```
LD M25
OUT Y5
```

