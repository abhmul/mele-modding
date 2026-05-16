# Combat Drone ASI Isolation Result

Follow-up investigation guide for future agents:
`post-hang-investigation-guide.md`.

```text
Save name or timestamp: Save 17 - Therum Ruins
Location/map: Therum
Shepard class: Vanguard
Squadmates: Tali, Wrex
Combat Drone rank: Rocket Drone
Enemy type: Geth
Difficulty: Insanity
```

## Mutation 1: Disable Function Logger Only


```text
Mutation 1 method:
Function Logger disabled? yes
Debug Logger still enabled? yes
Autoload support still enabled? yes
Anything else changed:
```

No crashes for all runs


## Mutation 2: Disable Function Logger And Debug Logger

```text
Mutation 2 method:
Function Logger disabled? yes
Debug Logger disabled? yes
Autoload support still enabled? yes
Anything else changed:
```

No crash for timeout.
No crash for first kill, but hung on second kill.

MassEffect1.exe remained visible in Task Manager after the hang.
