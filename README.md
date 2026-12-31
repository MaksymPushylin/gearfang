# Gearfang

A mobile multiplayer combat racing game. Drive over rockets, mines and shields on the track, use them on your rivals, then go back to the garage and upgrade the car.

### [▶ Play the demo in your browser](https://maksympushylin.github.io/gearfang/)

A race against five bots: any of the 16 cars, any of the four tracks. Nothing to install, no account. About 21 MB to download, works on a computer and on a phone.

One Godot 4.7 project holds the game client, the authoritative server and the tests. Android and browser builds, the server and all tools run in Docker.

![Night city: a scorpion buggy next to a hot rod with its shield up](web/preview.jpg)

**Version 0.1** · Android and browser · the demo is in English, the game itself is in Russian · [описание на русском](README.ru.md)

## Screenshots

| | |
|---|---|
| ![](docs/screens/race-canyon.jpg)<br>Canyon: a rival is wrecked | ![](docs/screens/race-snow.jpg)<br>Mountain pass: racing on ice |
| ![](docs/screens/race-port.jpg)<br>Port: the starting grid | ![](docs/screens/hub.jpg)<br>Garage with the legendary Kraken |
| ![](docs/screens/container.jpg)<br>A new car rolls out of a container | ![](docs/screens/abilities.jpg)<br>Abilities of a car and their upgrades |
| ![](docs/screens/parts.jpg)<br>Parts and set bonuses | ![](docs/screens/rating.jpg)<br>Rating table and leagues |
| ![](docs/screens/alliance.jpg)<br>Alliance chat | ![](docs/screens/quests.jpg)<br>Daily quests |

## The game

- **Races for six** on four tracks: port, canyon, icy mountain pass, night city. Drifting fills the nitro tank, a well-timed boost gives a perfect start.
- **Eight pickups** on the road: rocket, mine, machine gun, EMP, oil, shield, repair kit, nitro.
- **16 cars** in four rarities and four classes. Every car has one or two abilities of its own with a cooldown, from the Bumblebee's dash to the Kraken's tentacle that grabs the rival ahead and pulls you closer.
- **Upgrades in the spirit of hero collectors**: levels, stars, abilities, parts with set bonuses, boosters for a single race. A duplicate car is the player's choice: spend it on stars or dismantle it into materials.
- **Containers** with the odds shown on the screen and a guaranteed legendary car after a dry streak. There are no real payments in the game.
- **Leagues and 14-day seasons**, daily quests, a rating table.
- **Alliances** with common quests, a weekly cup, chat and a shop.
- **Rooms for friends** by a four-digit code. Bots take the empty places and are always marked as bots.

All the numbers are in the [game design document](docs/GDD.md) (in Russian).

## How it works

```mermaid
flowchart TB
    subgraph client ["Client: Android or browser"]
        view["3D view, driver's panel, menus"]
        csim["Race simulation: prediction"]
    end
    subgraph server ["Server: Godot without a window"]
        rules["Matchmaking, garage, alliances"]
        ssim["Race simulation: the truth"]
        store[("JSON files and backups")]
    end
    view --> csim
    view -- "JSON requests over WebSocket" --> rules
    csim -- "inputs, 30 per second" --> ssim
    ssim -- "binary snapshots, 15 per second" --> csim
    rules --> store
```

- **One simulation on both sides.** The race is a fixed-step simulation at 30 Hz written once in GDScript. The server runs it as the only truth; the client runs the same code to predict.
- **Prediction and reconciliation.** The client sends inputs only. When a snapshot arrives, it rewinds to the server state, replays the inputs the server has not seen yet and hides the difference with a short smoothing. Its clock speeds up or slows down by a few percent to keep the server's input queue short.
- **Small traffic.** A snapshot of six cars with all events takes about 320 bytes, so a race costs a player roughly 5 KB per second.
- **Lost connections.** A bot takes the wheel while a player is away, and the player returns to the same race. A place in a room is kept for two minutes. A silent dead line is noticed in seven seconds.
- **Rules live on the server.** Prices, drops, rewards and rating are pure functions shared with the client. The client uses them only to show numbers; every action is checked and applied by the server.
- **Data survives a power cut.** Each player is a separate file replaced by renaming, with the previous version kept next to it and hourly backups of everything.
- **Art is code.** Blender scripts build all 16 cars, the track scenery and the items. A small synthesizer in Python makes all 83 sounds, music included. The 122 pictograms and the number-plate font are drawn by scripts too. Everything is in [`art`](art), the style guide is in [docs/ART.md](docs/ART.md) (in Russian).

## Run it

You only need Docker. The first build downloads Godot with its export templates, about 1.3 GB.

```bash
docker compose build godot
docker compose run --rm godot web
docker compose up -d server gate
```

Open http://localhost:8095. Browsers run the game only on `localhost` or over HTTPS.

A race against bots needs no account: open http://localhost:8095/?train=port&car=fox. Tracks: `port`, `canyon`, `snow`, `city`. Add `&auto=1` to watch the computer drive.

| Action | Keyboard | Phone |
|---|---|---|
| Steer | A, D or arrows | slide a finger on the left half |
| Drift | Space | large blue button |
| Nitro | W or up arrow | teal button |
| Fire | J or Enter | crosshair button |
| Abilities | K, L | purple and orange buttons |
| Brake | S or down arrow | small round button |

### Android

Copy `.env.example` to `.env`, set the address of the computer that runs the server, then:

```bash
docker compose build android
docker compose run --rm android
```

The result is `build/android/gearfang.apk`, signed with a debug key.

### Browser demo

The demo is the same game without a server: the race simulation runs in the browser. Its texts are English: `scripts/data/en.gd` translates everything a guest can see, and the `demo` tests fail if a Russian word is left on any of its screens.

```bash
docker compose run --rm godot demo
```

The result is `build/demo`, a folder of static files for any hosting. GitHub Pages serves it from the `gh-pages` branch.

### Tests

```bash
docker compose run --rm godot test
```

Six suites, 424 checks:

| Suite | What it checks |
|---|---|
| `sim` | physics, weapons, abilities, bots |
| `rules` | upgrades, drop chances, rewards, rating |
| `net` | a real server in a separate process with several clients, lost connections and a restart |
| `ui` | a walk through every screen against a real server |
| `play` | whole races through the client and the server |
| `demo` | the browser demo: every car and track, a race to the finish without a server, every text in English |

## Project structure

| Folder | Contents |
|---|---|
| `scripts/data` | cars, abilities, parts, tracks, containers, quests, leagues: the tables that shape the balance |
| `scripts/rules` | upgrade, drop and reward rules shared by the server and the client |
| `scripts/sim` | the race: track, physics, weapons, abilities, bots |
| `scripts/server` | storage, player actions, alliances, matchmaking, race rooms |
| `scripts/net` | connection and the binary protocol |
| `scripts/view`, `scripts/ui`, `shaders` | the 3D world, driver's panel and menu screens |
| `art` | scripts that build models, sounds, icons and the font |
| `assets` | what those scripts produced |
| `docker` | images and build scripts |
| `web` | the page around the browser demo |
| `tests`, `tools` | tests and small helpers |

## Tech stack

Godot 4.7.2, GDScript, Godot shaders, WebSocket, Docker Compose, nginx, Blender 4.5 with Python, NumPy.

## Before putting it online

`docker-compose.yml` starts the server in development mode with buttons that give free resources. For a public server set `GF_DEV: "0"`, put HTTPS in front of it and sign the Android build with your own key.

## Credits

Body text uses [Commissioner](https://github.com/kosbarts/Commissioner) under the SIL Open Font License, see [the licence](assets/fonts/OFL-Commissioner.txt).
