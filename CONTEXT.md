# BioShock Remastered VR (fork)

How BioShock's own interface is presented inside the headset. This fork's work
is moving the game's flat, full-screen screens into the 3D world without losing
the world behind them.

## Screens and where they go

**Screen**:
One of the game's interface states shown to the player: the weapon radial, the
pause menu, the map, a vending machine, the in-game manual.
_Avoid_: menu (ambiguous: the pause menu is one screen among many), UI, HUD

**HUD**:
The always-on in-game overlay: health, EVE, ammo, prompts. Not a screen.
_Avoid_: interface (too broad)

**Route**:
The way a screen is presented in the headset. Every screen takes exactly one
route at a time.

**Flat route**:
The game's whole picture, world and screen together, shown as one flat image
in front of the player. The world loses its depth.
_Avoid_: menu screen, mono, theater (theater is the cutscene presentation)

**Composed-frame route**:
The flat route pinned at a spot in the room instead of in front of the face.
Used for machine screens listed as anchored.
_Avoid_: anchor screen

**Panel route**:
Only the screen's own interface is lifted onto a floating panel; the world keeps
rendering in 3D behind it.
_Avoid_: HUD quad route, in-game menu

**Panel**:
The floating surface the panel route draws onto. Same surface the HUD uses.
_Avoid_: quad, HUD quad

**Panel page**:
A screen named for the panel route by its game screen name: map, pause,
vending, in-game manual.
_Avoid_: panel movie, panel screen

**Pinned panel**:
A panel fixed in the room where it opened, straight ahead at head height. The
player can look away from it and walk their eyes around the room.
_Avoid_: world-locked, anchored (anchored belongs to the composed-frame route)

**Head-locked panel**:
A panel that stays centred in the view wherever the head turns.

## The radial

**Radial**:
The game's hold-to-open selection wheel. There are two: the **weapon radial**
(right hand) and the **plasmid radial** (left hand).
_Avoid_: wheel, weapon wheel menu, radial menu

**Hand radial**:
A radial on a panel beside the hand that opened it, upright, facing the head,
on the inside towards the other hand.

**Tap vs hold**:
A tap on the radial button draws the weapon or plasmid; only a hold opens the
radial. A tap never counts as an open radial.

## What stands still

**Paused**:
Game time has stopped: enemies, physics and animation freeze. Says nothing
about the player's view.
_Avoid_: frozen (overloaded)

**Held view**:
The player's head and hands stop tracking and the picture stays where it was
when the screen opened. The opposite is a **live view**.
_Avoid_: frozen, view freeze

**Desaturated world**:
The game's own greyed look of the world while a screen pauses it. Kept as is.

## The player's body

**Hands**:
The visible hands the player controls with the controllers.

**Sleeves**:
The forearm and sleeve parts of the game's arm model. The fork shows hands
only; visible sleeves are a defect.
_Avoid_: arms, arm model

**Hand lock**:
The moment the mod finds the player's hands in a newly loaded level and takes
control of them. Before it, the game's own static arms show.

**Settle**:
The wait after a weapon or plasmid switch until the hand's equip animation has
finished, before its pose is taken over.

**Crosshair dot**:
The mod's white aim dot attached to the aiming hand. Absent behind any screen
that pauses the game or uses the panel route.
_Avoid_: reticle (the game's own reticle is removed separately)

## Working

**Headset cycle**:
One build, one deploy, one play session by the tester, one log read. The unit
of verification; there is no automated test.

## Example dialogue

> **Dev:** "When the map opens, is the world **held**?"
> **Tester:** "No, it's **paused**, but I can look around."
> **Dev:** "Good: a **pinned panel** with a **live view**. The frame stayed in
> front of your face because only part of the **panel page** took the
> **panel route**."
