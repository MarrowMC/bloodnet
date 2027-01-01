# bloodnet and AE2: parity

State on 2026-12-30. bloodnet `lithography`, AE2 `main` at `002b0f1`, both for Minecraft 26.4.1.

This goes through every block, cable part and item that AE2's source registers, 185 in all, and says whether
bloodnet has it. It is strict:

- **Yes**: it does everything AE2's does.
- **Partly**: it is there and works, but at least one function or upgrade card is missing.
- **No**: it is not there.

Gaps that touch many blocks at once, such as special items in patterns and recipe viewers, are listed under
[How it behaves](#how-it-behaves) and do not lower the single entries. Not counted: AE2's 57 blocks of quartz, fluix and
sky stone that only decorate or grow, its technical blocks and its developers' tools.

[AE2_COMPARISON.md](AE2_COMPARISON.md) compares features instead of single entries and is milder: there, "Works"
means that the main job is done. It also has the numbers side by side.

## At a glance

| Area | In AE2 | Yes | Partly | No | Full parity |
|---|---|---|---|---|---|
| Network and cables | 11 | 11 | 0 | 0 | 100% |
| Energy | 7 | 5 | 1 | 1 | 71% |
| Storage | 30 | 14 | 0 | 16 | 47% |
| Terminals and monitors | 11 | 8 | 0 | 3 | 73% |
| Moving items in and out | 9 | 7 | 0 | 2 | 78% |
| Autocrafting | 16 | 16 | 0 | 0 | 100% |
| P2P, wireless, spatial and quantum | 16 | 10 | 1 | 5 | 62% |
| Upgrade cards | 9 | 9 | 0 | 0 | 100% |
| **The network itself** | **109** | **80** | **2** | **27** | **73%** |
| Tools | 31 | 0 | 4 | 27 | 0% |
| Materials and their machines | 45 | 17 | 0 | 28 | 38% |
| **Everything** | **185** | **97** | **6** | **82** | **52%** |

## The gaps you would notice first

1. **No wrench, and a Memory Card for tunnels only.** Machines are broken with a pickaxe, and the settings of one cannot be
   copied to the next.
2. **No planes.** Networks cannot break or place blocks in the world.
3. **No portable cells, ME Chest or Creative Storage Cell.** Storage starts with a Drive.
4. **Enchanted and other special items cannot be crafting ingredients.** They are stored like anything else, but patterns
   and the Crafting Terminal take plain items only.

Not a gap in the list, but good to know: bloodnet was only tried with one player, and not with a real second mod.

## How it behaves

| AE2 | Parity | What is missing |
|---|---|---|
| Channels: 8, 32, 32 for each Controller face, and 8 devices without a Controller | Yes |  |
| Cable shapes, colors, and up to six parts on one cable | Yes |  |
| Energy use and energy storage of every block both mods have | Yes | The Controller uses 6 a tick. AE2's guide says 6 and its source 3 |
| Storage priorities, and the byte and type rules of cells | Yes |  |
| Autocrafting plans, crafting storage, co-processors, blocking, Lock Crafting | Yes |  |
| Fluids in storage, buses, terminals and patterns | Partly | Terminals and patterns take buckets, no other fluid container |
| Items with enchantments, damage or a name in cells, terminals and buses | Yes |  |
| The same items in patterns and in the crafting grid | No | Patterns and the Crafting Terminal take plain items only. Tipped arrows, suspicious stew and dyed items cannot be crafted, because Marrow does not say what the result looks like |
| Hoppers, pipes and buses reaching into devices | Yes | Not tried with another mod's pipes |
| Small networks that feed a big one | Yes |  |
| Recipe viewers such as JEI and EMI | Partly | The + of Marrow's own viewer fills the crafting grid and patterns. Not tried with JEI or EMI, and nothing can be dragged from a viewer into a filter |
| Settings file for pack makers: channel mode, energy rates, wireless range and more | Yes |  |
| Meteorites and growing crystals in the world | No | Every recipe uses vanilla items |

## Upgrade cards

Every device that both mods have takes the same cards as in AE2, and as many of each:

| Device | Cards |
|---|---|
| Item cell | Fuzzy, Inverter, Equal Distribution, Overflow Destruction |
| Fluid cell | Inverter, Equal Distribution, Overflow Destruction |
| View Cell | Fuzzy, Inverter |
| Import Bus | Acceleration 4, Capacity 5, Redstone, Fuzzy, Inverter |
| Export Bus | Acceleration 4, Capacity 5, Redstone, Fuzzy, Crafting |
| Storage Bus | Capacity 5, Fuzzy, Inverter, Overflow Destruction |
| Interface, block and flat | Crafting, Fuzzy |
| Level Emitter | Fuzzy or Crafting |
| IO Port | Acceleration 3, Redstone |
| Assembler | Acceleration 5 |
| Generator | Acceleration 3, Energy 3 |
| Wireless Terminal, Wireless Crafting Terminal | Energy 2 |

## Every entry

### Network and cables

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| ME Controller | Controller | Yes |  |
| Glass, Covered, Smart, Dense Covered and Dense Smart Cable | The same five, in 16 colors | Yes |  |
| Quartz Fiber | Quartz Fiber | Yes |  |
| Toggle Bus, Inverted Toggle Bus | The same two | Yes |  |
| Cable Anchor | Cable Anchor | Yes |  |
| Cable Facade | Cable Facade | Yes |  |

### Energy

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| Energy Acceptor | Energy Acceptor | Yes |  |
| Energy Acceptor on a cable | - | No |  |
| Energy Cell, Dense and Creative Energy Cell | The same three, and a larger Core Energy Cell | Yes |  |
| Vibration Chamber | Generator | Partly | Burns every vanilla fuel, but none of other mods: Marrow does not tell a mod how long they burn |
| Crystal Resonance Generator | Passive Generator | Yes |  |

### Storage

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| ME Drive | Drive | Yes |  |
| ME Chest | - | No | A block for one cell with a Terminal on it |
| Item cells, 1k to 256k | The same five sizes | Yes |  |
| Fluid cells, 1k to 256k | The same five sizes | Yes |  |
| Portable item and fluid cells | - | No | Ten cells that open in the hand |
| Creative ME Storage Cell | - | No | An endless supply of what you set it to |
| View Cell | View Cell | Yes |  |
| Cell Workbench | Cell Workbench | Yes |  |
| ME IO Port | IO Port | Yes |  |
| Matter Condenser | - | No | Destroys items, and makes matter balls and singularities of them |
| Sky Stone Chest, Sky Stone Tank | - | No |  |

### Terminals and monitors

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| ME Terminal | Terminal | Yes |  |
| ME Crafting Terminal | Crafting Terminal | Yes |  |
| ME Pattern Encoding Terminal | Pattern Encoding Terminal | Yes |  |
| ME Pattern Access Terminal | Pattern Access Terminal | Yes |  |
| Wireless Terminal | Wireless Terminal | Yes |  |
| Wireless Crafting Terminal | Wireless Crafting Terminal | Yes |  |
| ME Storage Monitor, ME Conversion Monitor | The same two | Yes |  |
| Three Illuminated Panels | - | No | Lit panels for decoration |

### Moving items in and out

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| ME Import Bus | Import Bus | Yes |  |
| ME Export Bus | Export Bus | Yes |  |
| ME Storage Bus | Storage Bus | Yes |  |
| ME Interface, block and flat | Interface, Flat Interface | Yes |  |
| ME Level Emitter, ME Energy Level Emitter | The same two | Yes |  |
| ME Annihilation Plane, ME Formation Plane | - | No | Break and place blocks |

### Autocrafting

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| Crafting Unit, Co-Processing Unit, Crafting Monitor | The same three | Yes |  |
| Crafting Storage, 1k to 256k | The same five sizes | Yes |  |
| ME Pattern Provider, block and flat | Pattern Provider, Flat Pattern Provider | Yes |  |
| Molecular Assembler | Assembler | Yes |  |
| Blank, crafting, processing, smithing and stonecutting pattern | The same five | Yes |  |

### P2P, wireless, spatial and quantum

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| P2P Tunnels for channels, items, fluids and energy | One P2P Tunnel with the same four modes | Yes |  |
| P2P Tunnels for redstone and light | - | No |  |
| ME Wireless Access Point, Wireless Booster | The same two | Yes | With boosters the range and the energy use grow in another way |
| Spatial Pylon | Spatial Pylon | Yes | A move costs another amount of energy |
| Spatial IO Port | Spatial IO Port | Partly | Does not move blocks of other mods or spawners and does not start by redstone. Lifting a house takes four to five seconds and setting it down one, with the world frozen for about one second of each; AE2's is instant |
| Spatial cells, 2, 16 and 128 | The same three sizes | Yes |  |
| Spatial Anchor | - | No | Keeps a network's chunks loaded |
| ME Quantum Ring, ME Quantum Link Chamber | - | No | On hold |

### Upgrade cards

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| Capacity Card | Capacity Card | Yes |  |
| Equal Distribution Card, Overflow Destruction Card | The same two | Yes |  |
| Acceleration Card, Inverter Card, Fuzzy Card | The same three | Yes |  |
| Redstone Card, Crafting Card, Energy Card | The same three | Yes |  |

### Tools

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| Network Tool | Network Tool | Partly | Goes far beyond AE2's as an analyser, but does not take blocks apart and holds no cards |
| Memory Card | Memory Card | Partly | Links tunnels only: it copies no settings, and forgets the link when you leave the world |
| Paint balls, lumen paint balls, paint | - | No |  |
| Color Applicator | Click a placed cable with a dye | Partly | No tool that holds many dyes, and nothing but cables can be colored |
| Two wrenches, two cutting knives | - | No | Turn, take apart and name devices |
| Guide | A label on every block you point at | Partly | No book |
| Meteorite Compass | - | No |  |
| Entropy Manipulator, Charged Staff, Matter Cannon | - | No |  |
| Quartz and fluix axe, hoe, shovel, pickaxe and sword, Fluix Upgrade | - | No |  |

### Materials and their machines

| AE2 | bloodnet | Parity | What is missing |
|---|---|---|---|
| Storage components, 1k to 256k | The same five | Yes |  |
| Item and fluid cell housing | One Cell Housing for both | Yes |  |
| Inscriber | A fabrication line: Lithography Machine, Etcher and Deposition Chamber | Yes | Another machine on purpose, with the same job |
| Charger, Growth Accelerator, Wooden Crank | - | No |  |
| Light Detecting Fixture, Tiny TNT | - | No |  |
| Three processors | Nine circuits, made in a fabrication line. Three of them have two layers and need finer optics | Yes |  |
| Presses and printed circuits of the three processors | Masks, which a Mask Writer writes for circuits made before, and dies | Yes |  |
| Silicon Press, Printed Silicon, Name Press | - | No | The first two are not needed: a die goes into a Chip Carrier |
| Certus quartz, fluix, sky stone and ender materials | - | No |  |
| Matter ball, singularities | - | No |  |
| Basic and Advanced Card, cores, receiver, spatial components | - | No | Crafting steps only. bloodnet's recipes do without them |

## What would close the gaps

In the order I would build them. The last column is how many of the 88 open entries each step works on.

| | Step | What it brings | Entries |
|---|---|---|---|
| 1 | Small gaps | Spatial moves by redstone and with blocks of other mods, fuels of other mods in the Generator | 2 |
| 2 | Everyday tools | Wrench, full Memory Card, Color Applicator, guide book | 8 |
| 3 | More cells | Portable cells, ME Chest, Creative Storage Cell | 12 |
| 4 | Planes | Annihilation and Formation Plane | 2 |
| 5 | Smaller parts | Redstone and light tunnels, flat Energy Acceptor, Illuminated Panels | 6 |
| 6 | Quantum and Spatial Anchor | Quantum is on hold | 3 |
| 7 | Own materials | Quartz, fluix, Charger, meteorites, quartz tools | 55 |

The first five matter most in play, although they close few entries: most of the count is quartz tools and
other materials, which bloodnet's own recipes do without.

## Where bloodnet has more

- **Photolithography**: masks written by the player, machines that join into one line, wafers with several layers, and
  masks and circuits that any mod or data pack can add. Each mask costs circuits made with the ones before. Contact and
  Projection optics are built; Deep UV and Extreme UV are planned.
- **Network analyser**: a map in seven layers, a timeline, and a list of problems with how to fix them.
- **Cell Workbench**: a picture of what fills a cell, and raising a cell to the next size without emptying it.
- **Spatial storage**: a small model of the piece, a preview of where it lands, quarter turns, and setting it down anywhere.
- **Storage plan**: for each item, room set aside, a limit, stock to keep, and Refuse or Destroy when full.
- **Dashboards**: screens with tiles you choose, also pinned to the HUD.
- **Creative Energy Source**: any type and amount of power, for testing.
