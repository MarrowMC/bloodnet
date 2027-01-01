# bloodnet compared with Applied Energistics 2

State on 2026-12-30, Minecraft 26.4.1 on Marrow. AE2 is its `main` branch at `002b0f1` (2026-12-20), which is for
Minecraft 26.4.1 too.

AE2's guidebook and its source were both read: for the list of content, for the rules and the numbers, and for how some
of its parts work. Where this page says "the same", the rule or the number is the same on purpose. The art is
bloodnet's own.

On 2026-12-30 bloodnet's code was compared with AE2's part by part. No copied code was found, but some parts worked the way
AE2's do inside. Those were written again from what a player should see, and the tables below say where bloodnet
now behaves differently.

The recipes were compared too. Nine that had AE2's layout, or nearly, have one of their own now. Five are still the same,
because there is little else they could be: the Dense Energy Cell out of eight Energy Cells, the Crafting and the
Pattern Encoding Terminal, and the two Level Emitters.

Each row is one AE2 feature. The last column says where bloodnet stands on it.

| Status | Meaning |
|---|---|
| Works | Does what AE2's does, and was seen working in the running game. Small differences are named |
| Partly | It does its main job, but lacks something a player of AE2 would miss, or has other numbers |
| Different | bloodnet does this another way on purpose |
| Placeholder | The block exists and joins a network, but does nothing |
| Missing | Not started |

## Summary

bloodnet now has AE2's network, energy, storage, terminals, autocrafting, tunnels, wireless access
and spatial storage, stores items with data, joins chests and other networks through Storage Buses and
Interfaces, and has all of AE2's upgrade cards. It makes its circuits by photolithography, where AE2 has the
Inscriber. What is missing: planes, more kinds of cells, tools, and ores and crystals of its own.

Of the 80 AE2 features listed below, 55 work, 6 are partly there, 2 are done differently on purpose, 1 is a placeholder and 16 are missing.

| Area | AE2 features | Works | Partly | Different | Placeholder | Missing |
|---|---|---|---|---|---|---|
| Network and cables | 12 | 12 |  |  |  |  |
| Channels | 2 | 2 |  |  |  |  |
| Energy | 9 | 8 |  |  |  | 1 |
| Storage | 12 | 9 |  |  |  | 3 |
| Terminals and monitors | 12 | 10 | 1 |  |  | 1 |
| Moving items in and out | 9 | 7 |  |  |  | 2 |
| Autocrafting | 5 | 5 |  |  |  |  |
| Reach | 5 | 2 | 1 |  | 1 | 1 |
| Materials and machines | 8 |  | 1 | 1 |  | 6 |
| Tools and help | 6 |  | 3 | 1 |  | 2 |
| **All** | **80** | **55** | **6** | **2** | **1** | **16** |

Counted another way, by what a player can place: bloodnet has 24 of AE2's 37 machines and other working
blocks, and 26 of its 34 cable parts, cables included.

| | In bloodnet | Not in bloodnet |
|---|---|---|
| Blocks | Controller, Drive, Cell Workbench, IO Port, Energy Acceptor, Generator, Passive Generator, Energy Cell, Dense Energy Cell, Creative Energy Cell, Crafting Unit, Co-Processing Unit, five Crafting Storages, Crafting Monitor, Pattern Provider, Assembler, Interface, Wireless Access Point, Spatial Pylon, Spatial IO Port | ME Chest, Spatial Anchor, Quantum Ring, Quantum Link Chamber, Charger, Crank, Inscriber (a fabrication line does its job), Growth Accelerator, Matter Condenser, Sky Stone Chest, Sky Stone Tank, Light Detecting Fixture, Tiny TNT |
| Cable parts | five cables, Quartz Fiber, Cable Anchor, Toggle Bus, Inverted Toggle Bus, Import Bus, Export Bus, Storage Bus, flat Interface, Level Emitter, Energy Level Emitter, flat Pattern Provider, Terminal, Crafting, Pattern Encoding and Pattern Access Terminal, Storage Monitor, Conversion Monitor, and tunnels for channels, items, fluids and energy | Formation Plane, Annihilation Plane, flat Energy Acceptor, three Illuminated Panels, tunnels for redstone and light |

The biggest gaps, in the order a player would hit them:

1. **No wrench, and a Memory Card for tunnels only.** Machines are broken with a pickaxe, and the settings
   of one cannot be copied to the next.
2. **No planes.** Networks cannot break or place blocks in the world.
3. **No portable cells, ME Chest or Creative Storage Cell.**
4. **Special items cannot be crafting ingredients.** They are stored like anything else, but patterns and the
   Crafting Terminal take plain items only.
5. **No ores or crystals of its own.** Silicon, wafers and circuits are all made from vanilla items.
6. **Not tried with other people or other mods.** See the limits below.

## Numbers

Read from AE2's source and from bloodnet's, with AE2's default settings.

| | AE2 | bloodnet | Same |
|---|---|---|---|
| Channels: cable, dense cable, Controller face, no Controller | 8, 32, 32, 8 | 8, 32, 32, 8 | yes |
| Upkeep of a channel | 1/128 a tick for each block it passes | the same | yes |
| Energy stored: Controller, Energy Cell, Dense Energy Cell | 8,000, 200,000, 1,600,000 | the same | yes |
| Energy every other block adds | 25 | 25 | yes |
| Generator: per tick, at least, for one tick of fuel | 40, 4, 5 | the same | yes |
| Generator with 3 Acceleration Cards, with 3 Energy Cards | 100 a tick, 2.5 times the energy | the same | yes |
| Passive Generator | 20 a tick | 20 a tick | yes |
| FE for one AE or BU | 2 | 2 | yes |
| Controller upkeep, each block | 6 a tick in its guide, 3 in its source | 6 a tick | yes |
| Drive upkeep | 2 a tick | 2 a tick | yes |
| Cell upkeep in a Drive, 1k to 256k | 0.5, 1, 1.5, 2, 2.5 a tick | the same | yes |
| Crafting CPU upkeep, each block | 1 a tick | 1 a tick | yes |
| Tunnel upkeep | 2 a tick | 2 a tick | yes |
| Storage Monitor upkeep | 1/16 a tick | 1/16 a tick | yes |
| Terminals, buses, IO Port, Spatial Pylon | 0.5, 1, 1, 0.5 a tick | the same | yes |
| Energy tax of an energy tunnel | 2.5% | 2.5% | yes |
| Cell: kinds of item, kinds of fluid | 63, 18 | 63, 18 | yes |
| Cell: bytes for each kind, 1k to 256k | 8, 32, 128, 512, 2,048 | the same | yes |
| IO Port with 0 to 3 cards | 256, 512, 1,024, 2,048 a tick | the same | yes |
| Import and Export Bus, items a second with 0 to 4 cards | 4, 32, 128, 256, 384 | the same | yes |
| Filter slots of a bus | 18, up to 63 with cards | the same | yes |
| Pattern: inputs and outputs of a processing pattern | 81, 27 | 81, 27 | yes |
| Assembler with 0 to 5 cards, ticks a craft | 10, 8, 6, 5, 4, 2 | the same | yes |
| Assembler, energy a craft with 0 and 5 cards | 100, 500 | the same | yes |
| Size of a crafting job | a formula of its own | the bytes its items would take in one storage cell | no |
| Interface: slots, items and fluid in one | 9, 64, 4 buckets | the same | yes |
| Wireless reach with n boosters | 16 + n^1.5 blocks | 16 + 8n blocks. Both reach 528 with 64 | no |
| Wireless upkeep with n boosters | 8 + n^(1 + n/64) a tick | 8 + n + n(n - 1)/8 a tick | no |
| Wireless Terminal battery with 0 to 2 cards | 1,600,000, 3,200,000, 4,800,000 | the same | yes |
| Spatial storage energy | (volume x 1,250) ^ up to 1.35 | volume x 1,250, and up to 20 times that with next to no pylons | no |

## 1. Network and cables

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Controller | The core of a network; one per network | Controller: blocks placed together act as one, with the same shape rules (7 blocks at most, no crossings). It holds energy, no items, and takes in power from other mods by itself | Works |
| Ad-hoc network | Up to 8 devices work with no Controller | The same. A ninth device stops all of them | Works |
| Glass Cable | Carries 8 channels | The same | Works |
| Covered Cable | Same 8 channels as glass; only looks different | The same | Works |
| Dense Cable | Carries 32 channels | The same, and it takes no part but a Cable Anchor | Works |
| Smart Cable, Dense Smart Cable | Show on the cable how many channels are in use | The same: lit lines on the cable, and the count when you point at it | Works |
| Cable colours | Dyed cables do not join each other; a terminal takes its cable's colour | The same 16 colours, made with a dye and washed with water. Dyed smart and dense cables are dyed, not crafted from dyed ones | Works |
| Cable Anchor | Stops two neighbouring cables from joining | The same | Works |
| Facades | Hide a cable behind the look of any block | Any full, plain block, also of other mods (tried with one test mod). Stairs, slabs and bloodnet's own machines are refused | Works |
| Parts sharing a cable's block | One cable block carries a part on each face: terminal, bus, monitor | The same, and parts also sit on a wall without a cable | Works |
| Toggle Bus | Redstone switches a connection on and off | Toggle Bus and Inverted Toggle Bus | Works |
| Quartz Fiber | Shares power between two networks without joining them | The same | Works |

## 2. Channels

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Channels | Every device uses one. A cable carries 8, a dense cable 32, each Controller face 32. Devices past the limit shut down | The same numbers. A device without a channel says which limit it hit | Works |
| Channel routing | Channels take the shortest path to the Controller, so layout matters | A route has as few machines on it as it can, then as little normal cable, and then it is as short as it can be. The devices with the shortest routes are served first | Works |

## 3. Energy

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Network energy | One pool per network, in AE. 2 FE make 1 AE. A network without energy stops | The same in BU, bioenergetic units: 2 FE make 1 BU | Works |
| Controller upkeep | Stores 8,000 AE and uses 6 AE a tick | The same in BU | Works |
| Device upkeep | Every device uses energy while idle, and moving items costs energy | The same, for devices, cells, channels and for moving items. See the numbers below | Works |
| Energy Acceptor | Takes power from other mods' cables | The same, as a block only; AE2 also has a flat one. Tried with the Creative Energy Source only, no other mod's cable yet | Works |
| Energy Cell, Dense Energy Cell | Store 200,000 and 1,600,000 AE | The same, and a Core Energy Cell with 12,800,000 BU | Works |
| Creative Energy Cell | Endless energy | The same | Works |
| Vibration Chamber | Burns furnace fuel, 40 AE a tick by default | Generator: the same rates, also with Acceleration and Energy Cards. It burns every vanilla fuel, but none of other mods, and is at full rate at once | Works |
| Crystal Resonance Generator | A small free trickle; one per network | Passive Generator: the same, 20 BU a tick, and one for all networks joined by Quartz Fibers | Works |
| Crank and Charger | Hand power for the first machines; charges tools and crystals | None. A Wireless Terminal is charged at an Energy Cell or Energy Acceptor | Missing |

## 4. Storage

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Drive | Holds 10 storage cells | The same. Drives stack into a rack, and every cell shows a light. Hoppers and buses can swap its cells | Works |
| Storage cells 1k to 256k | Items you carry and slot into a Drive | The same five sizes. A cell keeps its contents wherever it goes. An empty one can be taken apart again | Works |
| Bytes and types | A cell counts bytes, 8 items to a byte, and holds at most 63 kinds of item or 18 of fluid | The same | Works |
| Fluid cells | Store fluids | The same five sizes | Works |
| Items with data | Enchanted, damaged and named items, potions, filled shulker boxes: a cell takes them all, each as a kind of its own | The same, in cells, Terminals, buses and behind Storage Buses. When a mod or data pack is removed, its items stay in storage until it is back. Patterns and the Crafting Terminal take plain items only | Works |
| Portable cells | Ten cells with a small terminal and a battery of their own, for the pocket | None | Missing |
| Creative Storage Cell | An endless source of what it is set to | None | Missing |
| ME Chest | A one-cell network with its own terminal | None | Missing |
| Cell Workbench, partitions | Choose which items a cell accepts | The same by item, tag or mod, with four cards, and a button that sets a cell to what is in it. It also draws what fills a cell and raises a cell to the next size without emptying it | Works |
| Storage priority | Which storage fills first | The same, for each Drive | Works |
| IO Port | Empties or fills a cell quickly | The same: 256 items a tick, up to 2,048 with three Acceleration Cards, and a Redstone Card | Works |
| View Cell | Limits what a terminal lists | The same: programmed at the Cell Workbench, five slots in every Terminal | Works |

## 5. Terminals and monitors

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Terminal | Lists everything stored; put in, take out, search | The same clicks as AE2, search by name, `@mod` and `#tag`, a "Store all" button. No patterns (regex) in the search | Works |
| Terminal settings | Sort by name, mod or amount; filter; resize | The same, kept for each player, and AE2's options: messages for finished crafts, crafted items on top, clearing the grid, and how the search starts | Works |
| Crafting Terminal | A terminal with a crafting grid fed from storage | The same | Works |
| Pattern Encoding Terminal | Writes recipes onto patterns | The same, with fluids and exact amounts in processing patterns | Works |
| Pattern Access Terminal | Reaches every Pattern Provider from one screen | The same, with the choice of which Providers it shows | Works |
| Wireless Terminals | A terminal in your hand | Wireless Terminal and Wireless Crafting Terminal: linked at an Access Point, with a battery, Energy Cards and a key to open them | Works |
| Storage Monitor | Shows the amount of one item on a cable face | The same, also for a fluid. It needs no channel | Works |
| Conversion Monitor | A Storage Monitor you can click to take or put that item | The same, also with buckets, and it asks for crafting when there is none | Works |
| Crafting Monitor | Shows the job a Crafting CPU is running | The same, as a block of the CPU: the item it makes and how many are left, or that it is idle | Works |
| Illuminated Panels | Lit decorative screens | None | Missing |
| Recipe viewer | JEI or EMI fills the crafting grid and patterns with a click, and drops items into filters | The + of Marrow's own viewer fills the crafting grid and patterns. Not tried with JEI or EMI, and nothing can be dragged into a filter | Partly |
| Fluids in terminals | Terminals list and handle fluids | Listed in buckets; an empty or full bucket fills or empties on a click | Works |

## 6. Moving items in and out

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Import Bus | A small part on a cable that pulls from the chest it faces | The same, for items and fluids, with the same speed, filter slots and all five kinds of card. It also empties bloodnet's own devices | Works |
| Export Bus | A small part on a cable that pushes chosen items into the chest it faces | The same, with the same speed, filter slots and all five kinds of card. It can ask for crafting, and takes its slots first to last, in turn or at random. The last two have only been unit tested | Works |
| Storage Bus | Makes a chest or another mod's storage part of the network | The same, for chests, barrels, tanks and other blocks with slots, with a priority, filters, three modes and AE2's cards. Not tried with another mod's storage | Works |
| Interface | A small buffer that keeps set items in stock for pipes and machines | The same, as a block and flat: nine slots for items or fluids, a priority, a Crafting and a Fuzzy Card | Works |
| Formation Plane | Places blocks or drops items into the world | None | Missing |
| Annihilation Plane | Breaks blocks and picks up items | None | Missing |
| Level Emitter | Redstone signal from the amount of an item, or of energy | Level Emitter for items and fluids and Energy Level Emitter, with a Fuzzy or Crafting Card | Works |
| Upgrade cards | Speed, capacity, fuzzy, inverter, redstone and crafting cards for devices | All nine kinds, in the same devices and as many of each as in AE2 | Works |
| Subnetworks | A small network feeding a big one through a Storage Bus or Interface | The same: a Storage Bus on an Interface with nothing set reaches the whole other network, and Pattern Providers send into Interfaces of other networks | Works |

## 7. Autocrafting

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Patterns | Recipes saved on an item: crafting, processing, smithing, stonecutting | All four. Recipes whose result differs only in its data, like dyed armour, are refused | Works |
| Pattern Provider | Pushes a pattern's ingredients into the machine next to it | The same: nine patterns, blocking, priority, hiding from the Pattern Access Terminal, all of Lock Crafting, sending to one side only, and a flat one for cables | Works |
| Molecular Assembler | Crafts crafting-table patterns | Assembler: the same speed and energy, also with Acceleration Cards, and also for stonecutting and smithing. It works beside a Pattern Provider, or alone with a pattern in its own slot | Works |
| Crafting CPU | A multiblock of Crafting Units, Crafting Storage and Co-Processing Units; one job per CPU | The same, and it can be kept for players or for machines | Works |
| Crafting requests | Ask for an item in a terminal, or let an Export Bus or Level Emitter ask | From every Terminal and Conversion Monitor, and by Export Buses, Interfaces and Level Emitters with a Crafting Card. Where an ingredient comes from is bloodnet's own rule: stored, then made, then called for by a Level Emitter, else missing. The README has it in full | Works |

## 8. Reach

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| P2P Tunnels | Carry items, fluids, power, redstone, light or channels between two faces | Items, fluids, energy and channels. No redstone or light | Partly |
| Spatial Anchor | Keeps the chunks of its network loaded | None. bloodnet keeps counting a network's storage where nobody is near, but buses and Providers there cannot reach a chest or a machine. Read from the code, not tried in the game | Missing |
| Quantum Network Bridge | Joins a network across any distance or dimension | Network Bridge: a block with a model. On hold | Placeholder |
| Wireless Access Point, Wireless Booster | Give wireless terminals their range | The same without boosters. With them the range and the energy use grow in another way | Works |
| Spatial storage | Pylons, a Spatial IO Port and spatial cells swap a piece of the world with the inside of a cell. A redstone signal starts it | The same blocks and three sizes of cell. The piece can also be set down anywhere, turned, with a preview, and is shown as a small model. What it costs goes by the size of the box and the number of pylons. Lifting a house takes four to five seconds and setting it down one, with the world frozen for about one second of each, where AE2's is instant. Started from the port's screen, not by redstone. Blocks of other mods and spawners are refused | Works |

## 9. Materials and machines

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Certus quartz, fluix, sky stone, meteorites | The mod's own materials, found and grown in the world | None. Silicon, Fiber and circuits are made from vanilla items | Missing |
| Inscriber, presses, processors | Make logic, calculation and engineering processors | Nine circuits by photolithography: a Mask Writer writes masks for circuits made before, and a Lithography Machine, an Etcher and a Deposition Chamber in a row turn wafers into dies. So far with the first two of four sets of optics | Different |
| Growth Accelerator | Speeds up crystal growth | None | Missing |
| Matter Condenser | A bin, or turns waste into matter balls | No bin. An Overflow Destruction Card or a Plan rule can destroy the overflow of an item | Missing |
| Sky Stone Chest and Tank | A chest and a tank in the mod's own look | None | Missing |
| Light Detecting Fixture | A lamp that gives a redstone signal by the light around it | None | Missing |
| Tiny TNT | A small charge that breaks blocks and drops everything | None | Missing |
| Decorative blocks | Quartz, sky stone and glass building blocks | Casing | Partly |

## 10. Tools and help

| AE2 | What it does in AE2 | bloodnet today | Status |
|---|---|---|---|
| Wrench | Rotates and dismantles blocks and parts | None | Missing |
| Network Tool | A wrench that shows network status and holds upgrade cards | Network Tool: opens the network analyser, and shows the network through walls while in hand. It is no wrench | Different |
| Memory Card | Copies settings between devices; links P2P tunnels | Links tunnels, but forgets the link when the world is left. It does not copy settings or cards | Partly |
| Color Applicator, paintballs | Recolour cables | No tool. A click with a dye colours a placed cable | Partly |
| Matter Cannon, Entropy Manipulator, Charged Staff, quartz and fluix tools | Powered tools and tool sets | None | Missing |
| Guide | A book that explains every block | None. Pointing at a placed block shows a label with its name, job and network state | Partly |

## Only in bloodnet

These have no direct AE2 counterpart.

| Feature | What it does |
|---|---|
| Network analyser | A map of the network in seven layers (health, channels, energy, traffic, storage, distance, last fault), the details of any block, a timeline, and a list of problems with how to fix them. The layers also show in the world, through walls: one faint outline around blocks that belong together, faults in red with what to do, and the way of the looked-at block to the Controller |
| Photolithography | Machines that join into one line, reusable masks, circuits of several layers, and recipe files with which any mod or data pack adds masks and circuits |
| Cell Workbench | Draws what fills a cell, and raises a cell to the next size without emptying it |
| Spatial storage | A small model of the lifted piece, a preview of where it lands, quarter turns, and setting it down anywhere |
| Storage plan | Per item: room set aside, a limit, stock to keep, and Refuse or Destroy when full |
| Dashboards | Screens with tiles you choose: stock, traffic, energy and faults. Pin one to the HUD |
| Look-at label | Point at a block to see what it is, what it does and how its network is doing |
| Creative Energy Source | One block that gives out any type of power, at any amount, for testing |

Managed networking with ethernet-style cabling, switches and server racks is planned for later, once
this foundation is solid. The Network Bridge waits for the same decision.

## Limits that are not about AE2

- Minecraft 26.4.1 only. Not tried on a dedicated server or with two players.
- Not tried with a real second mod: only with a small test mod, for facades and buses.
- With View Bobbing on, everything bloodnet draws itself slides while walking on Marrow before 0.3.12.
  Newer versions have it fixed.
- A cable piece that holds parts looks darker than the plain cable beside it, because Marrow lights
  what a mod draws differently from blocks.

## Suggested order

1. A run on a dedicated server with two players, and one with other mods.
2. Everyday tools: a wrench, a full Memory Card, a Color Applicator, a guide.
3. More cells: portable cells, ME Chest, Creative Storage Cell.
4. Planes.
5. Materials and machines.
