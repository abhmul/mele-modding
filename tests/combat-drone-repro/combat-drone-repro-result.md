# Combat Drone Reproduction

## Before you Start

```
Save name or timestamp: Save 18 - Therum Ruins
    - Time Played: 6h06m
    - Last Played: 2026-05-15 12:38
Location/map: Therum
Shepard class: Vanguard
Squadmates: Tali, Wrex
Combat Drone rank, if visible: Rocket Drone
Enemy type: Geth
Difficulty: Insanity
Any obvious nearby hazards or scripted events: None
```

## Run 1: Timeout Control

```text
Run 1 timeout result: stable
Did the drone disappear normally? Yes
Did the game freeze, crash, or stutter? No
Approximate time until disappearance: ~30s
Anything unusual: none
```

## Run 2: Enemy-Kill Repro

```text
Run 2 enemy-kill result: stable
Did the game freeze? no
Did the game close to desktop? no
Did audio continue? yes
Could you alt-tab? yes
Did Windows show an error? no
Did it recover after 30 to 60 seconds? n/a
How long after drone death did the problem start? n/a
Anything unusual: Drone seemed to die normally.
```

One major difference is we now have some ASI debugger tools running that we set up earlier through ME3Tweaks. Not sure if this could be causing things to proceed more smoothly.

## Run 3: Recast Existing Drone

Purpose: test PTO's own "remove old drone before spawning a new one" path.

This is impossible because the drone's timeout is shorter than the cooldown.