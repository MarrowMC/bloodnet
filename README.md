# bloodnet

A digital storage and logistics network for Minecraft 26.4.1, in the spirit of Applied Energistics 2.
It runs on the [Marrow](https://github.com/MarrowMC/marrow) mod loader and is written in Blood.
It needs a Marrow newer than v0.3.30, or a build of Marrow's `main` branch, for the calls that move
blocks in spatial storage.
All code and art are original.

The look is a dark machine with hints of red: the Controller is a block of dark steel with fine
glowing circuits, and thin cables carry a red seam from it to every machine. A block's shape says
what it does: a Drive is a server rack with a slot and a light for every cell, the Assembler a dark room
with the item it makes in the middle, the Pattern Provider a cube with a mint hatch on every side it sends to, the
Interface one with two red plates and a lit slot between them, and the
Crafting CPU one framed machine with light in its seams and a screen that shows the job. Creative-only blocks are plain purple cubes. The
design language every model is held to is written at the top of `tools/art/blocks.py`.

## Blocks

Names follow AE2 for now. Registry ids (`bloodnet:<id>`) keep the original working names.

| Block | Id | What it does | State |
|---|---|---|---|
| Controller | `heart` | The core of a network. Blocks placed together act as one, and their lines join. The lines slowly change colour while the network runs, are dark without power, and turn red when something is wrong. Stores 8,000 BU, uses 6 a tick, and gives 32 channels on each face. Without one, up to 8 devices work as an ad-hoc network. | works |
| Glass / Covered Cable | `capillary`, `vein` | Join blocks into a network and carry 8 channels. Parts go on their sides, up to six on one cable. | works |
| Dense Cable | `artery` | Carries 32 channels. Takes Cable Anchors only. | works |
| Smart / Dense Smart Cable | `nerve`, `spine` | The same as 8 and 32 channels, and show how many are in use. | works |
| Cable Anchor | `anchor` | Keeps a cable from connecting on that side. | works |
| Toggle Bus, Inverted Toggle Bus | `toggle`, `toggle_inverted` | Connect on their side only with, or only without, a redstone signal. | works |
| Quartz Fiber | `fiber` | Shares energy between two networks and keeps them apart. | works |
| Cable Facade | `facade` | Hides a side of a cable behind the look of any full, plain block, also of other mods. | works |
| Drive | `drive` | Holds 10 storage cells, with a priority. Drives stack into a rack. | works |
| Cell Workbench | `cell_workbench` | Shows what fills a cell, sets what it takes, fits cards and raises its size. | works |
| IO Port | `io_port` | Empties cells into the network or fills them from it, 256 items a tick. Up to three Acceleration Cards double that each, and with a Redstone Card a button says when it works. | works |
| Energy Acceptor | `acceptor` | Takes in power from other mods. 2 FE make 1 BU. | works |
| Energy / Dense / Core Energy Cell | `cell`, `dense_cell`, `core_cell` | Store 200,000 / 1,600,000 / 12,800,000 BU. | works |
| Generator, Passive Generator | `burner`, `pacemaker` | Make up to 40 BU a tick out of furnace fuel, and 20 out of nothing. The Generator holds three cards: each Acceleration Card adds 20 BU a tick, each Energy Card half as much again of what the fuel gives. | works |
| Creative Energy Cell, Creative Energy Source | `creative_cell`, `creative_source` | Endless energy for a network, and any type and amount of power for the blocks around. | works |
| Terminal | `console` | A small screen that hangs on a face. Lists everything stored; put items in, take them out. | works |
| Dashboard | `monitor` | A small screen that hangs on a face. Tiles you lay out yourself: stock, traffic, faults. | works |
| Storage Monitor | `storage_monitor` | A flat screen on a cable or wall. Shows one item or fluid and how much of it the network has. Needs no channel. | works |
| Conversion Monitor | `conversion_monitor` | The same, and a click takes that item out or puts more of it in. | works |
| Import Bus | `intake` | A flat part on a cable. Pulls items and fluids out of the chest, furnace, machine or tank it faces: everything, or only what its 18 filter slots name. Takes cards. | works |
| Export Bus | `outlet` | A flat part on a cable. Sends the up to 18 items and fluids you choose into what it faces. Takes cards. | works |
| Storage Bus | `storage_bus` | A flat part on a cable. Makes the chest, barrel or tank it faces part of the network's storage, with a priority like a Drive's. | works |
| Interface | `interface` | Keeps nine kinds of items or fluids in stock for hoppers, pipes and buses. What it is not set to keep goes into the network. | works |
| Flat Interface | `flat_interface` | The same for one side of a cable. One turns into the other on a crafting grid. | works |
| Level Emitter | `level_emitter` | A flat part on a cable. Gives redstone on its side while the network holds as much of an item or fluid as you set, or while it holds less. Needs no channel. | works |
| Energy Level Emitter | `energy_level_emitter` | The same for the energy in the network. | works |
| P2P Tunnel | `tunnel` | A flat part on a cable. Carries 32 channels, items, fluids or energy from one input to any number of outputs on the same network. | works |
| Crafting CPU | `cortex`, `craft_storage_1k` to `_256k`, `co_processor`, `crafting_monitor` | A solid box of these blocks, with at least one Crafting Storage, runs one crafting job at a time. | works |
| Pattern Provider | `pattern_provider` | Holds nine patterns. Hands the ingredients to an Assembler, machine or chest beside it and collects what comes out. Can wait for redstone or for the result, and can send to one side only. | works |
| Flat Pattern Provider | `flat_pattern_provider` | The same as a flat part on a cable, for the one thing it sits against. Craft it from the block, and back. | works |
| Assembler | `workcell` | Crafts the crafting, stonecutting and smithing patterns of a Pattern Provider beside it, one in half a second. With a pattern in its own slot it works alone. Up to five Acceleration Cards make it faster, down to a tenth of a second, for more energy: 100 BU for a craft without cards, 500 BU with five. | works |
| Lithography Machine | `lithography_machine` | The head of a fabrication line: exposes wafers through up to nine masks. Takes finer optics. | works |
| Etcher, Deposition Chamber | `etcher`, `deposition_chamber` | The rest of the line. Beside a Lithography Machine they join it. More of them make it faster. | works |
| Mask Writer | `mask_writer` | Writes a design on a blank mask, and makes finer optics. Most of it costs circuits. | works |
| Pattern Encoding, Pattern Access and Crafting Terminal | `pattern_terminal`, `pattern_access_terminal`, `crafting_terminal` | Write patterns, reach the patterns in every Provider, and craft by hand out of storage. | works |
| Network Bridge | `shunt` | Will join two networks. | placeholder |
| Casing | `cover` | Decoration. | works |
| Wireless Access Point | `access_point` | Hangs on a face. Wireless Terminals work around it. | works |
| Spatial Pylon | `spatial_pylon` | Pylons along three edges frame a piece of the world. | works |
| Spatial IO Port | `spatial_port` | Lifts that piece into a spatial cell and sets it down elsewhere. | works |

Every cable also comes in 16 colours. Click it with a dye to colour it and with the same dye again to undo
that, or craft eight around a dye or a water bucket. Cables of two colours do not join; a plain one joins all.

Storage cells hold 1k, 4k, 16k, 64k or 256k bytes of items or of fluids, and keep them wherever the cell
goes. A cell counts bytes as in AE2, 8 items to a byte, and holds at most 63 kinds of item or 18 of fluid.
Sneak and right-click with an empty one to take it apart: you get its component, its housing and its cards back.

Items: Fiber (`filament`) and nine kinds of circuit are crafting parts, see [Making chips](#making-chips). The Logic
Circuit (`lattice`) was the Processor in older versions; those you have are Logic Circuits now. The Network Tool
(`stethoscope`) opens the network analyser: a map of the network in seven layers, with five large
figures under it (health, energy, channels, storage and traffic), the details of any block, a timeline
and a list of problems that starts with what to do. While it is in hand, blocks that belong together get
one faint outline, also through walls. Faults glow red with what to do beside them, and the block you
look at lights up its way to the Controller. Sneaking and using it changes the layer. The Memory Card (`memory_card`) links tunnels.

### Linking a P2P Tunnel

1. Put a P2P Tunnel on the cable at both places.
2. Right-click an end with a chest or hopper for items, a bucket for fluids, an Energy Cell for
   energy, or a cable for channels, which is what a new one carries.
3. Sneak and right-click the input with a Memory Card, then right-click each output with it.
   Outputs take on what the input carries.

Buses and tunnels leave a chest with unrolled loot alone until somebody has opened it. The
network stores plain items only, so Terminals and buses leave stacks with damage, enchantments or a name; an
item tunnel passes them on as they are.

### Getting started in a world

1. Place a Controller.
2. Run cable from it. A cable is one thin line: it grows an arm towards every machine or cable
   it touches, and a straight run has no joints. A machine grows a hookup on the wall a cable
   meets.
3. Give it energy: a Generator with coal in it, a Passive Generator, or a Creative Energy Cell.
4. Put a Drive on the cable, right-click it and add a storage cell.
5. Hang a Terminal on the cable: right-click the side of a cable (or any block) with it. A
   Terminal or a Dashboard hangs on the face you click and looks away from it, like an
   item frame, in all six directions. The plug on its back reaches into the block behind, so
   on a cable it is plugged in. A screen also joins a network it merely touches.
6. Right-click the Terminal.

Point at any bloodnet block and a label in the top right corner says what it is, what it does,
how its network is doing and what a right-click opens.

### The list in a Terminal

Every Terminal, the Wireless Terminal too, has the same list and the same clicks.

- The buttons on the left sort by amount, name or mod, turn the order round, choose between items and
  fluids and between what is stored and what can be crafted, and change the height. They are kept for each player.
- Search by name, by `@mod` and by `#tag`, or by several of them at once.
- Left-click takes a stack, right-click half of one. With something in hand, left puts it all down and
  right just one. Shift moves a stack straight to or from the inventory.
- Click a fluid with an empty bucket to fill it. Right-click the list with a full one to empty it into storage; that
  needs a fluid cell in a Drive.
- A green plus marks what the network can craft. Click it when there is none, or middle-click it, to ask
  for more. The hammer button shows the running jobs.
- Up to five View Cells on the right narrow the list down to what is in their filters. Set those at a
  Cell Workbench.

### Storage and Conversion Monitors

Right-click one with an item, or with a full bucket for a fluid, to choose what it shows. An empty hand
clears it again, and locks or unlocks it while you sneak. A Conversion Monitor gives a stack
for a left-click, or one item while you sneak, and offers to craft what is not there. A right-click puts in
more of what it shows. A locked one takes in whatever you hold, and with an empty hand all you carry of
what it shows. Holding the button down after putting something in, or a quick second click, does not clear it.
To take a Conversion Monitor off, clear it first.

### Buses and their cards

Right-click a bus to set its filter. It moves 1 item, or an eighth of a bucket, 4 times a second. Right-click it
with a card, or click the card in your inventory while its screen is open, to put it in. Five fit in one bus:

| Card | What it does |
|---|---|
| Acceleration Card | 32, 128, 256 or 384 items a second with one to four of them |
| Capacity Card | Nine more filter slots each, up to 63 |
| Redstone Card | A button on the screen says when the bus works: always, with a signal, without one, or once per pulse |
| Fuzzy Card | The filter also covers what is nearly the same: another colour of wool, a sword of another metal |
| Inverter Card | For the Import Bus: the filter lists what it leaves alone |
| Crafting Card | For the Export Bus: it has crafted what the network does not have. A button sets it to craft only and leave the stock alone. In a Level Emitter: redstone while the item is being crafted, whatever the amount. Its button can also have crafting call for the item with that redstone, for example from a farm, when it is neither stored nor can be made |

An Export Bus goes through its filter in order, in turn or at random, as its button says. What it has crafted
goes straight into what it faces, and needs a crafting CPU that works for machines.

### Storage Buses

A Storage Bus makes what it faces part of the network. Everything in there shows in Terminals and can be used
like what is in a cell, and what goes into storage goes in there too, by priority. Others may change the chest
at any time: the list follows within a fifth of a second, or within a second for a container of another mod.

- **The filter** says what goes in. *Filter: in, out* also lets only that be seen and taken out.
- **In and out**, *In only*, *Out only*: what the network may do with it.
- **Lists everything** also shows what cannot be taken out, such as what an *In only* bus put there.
- **Use contents** sets the filter to what is in there now.
- It takes Capacity, Fuzzy, Inverter and Overflow Destruction Cards, five in all. With the last one, what the
  filter takes and has no room for is destroyed.

### Interfaces

An Interface has nine slots. Click an item in your inventory to have it kept in the next free one, or right-click a
full bucket for its fluid, and set how many. The Interface fills the slot from the network and sends back what is too
much. Hoppers, pipes, buses and Pattern Providers of other networks can take from the slots and put things in.
What the network does not have it tries again, first after less than half a second and then about every three seconds.

- **With nothing set**, whatever is put in goes straight into the network.
- **Crafting Card**: what the network runs out of is crafted. **Fuzzy Card**: worn or named items will do as well.
  It holds one of the two.
- **Priority** decides which of several Interfaces is filled first.

Networks that are not joined by a cable work together through them:

- A Storage Bus on an Interface with nothing set has the whole network behind it: a small network, with its own chests
  and channels, then feeds a big one. Two networks may look at each other; everything still counts once.
- A Storage Bus on an Interface that is set has only what is in the nine slots.
- An Interface is no storage for a Storage Bus of its own network: what it keeps was taken out for something else.
- A Pattern Provider beside an Interface of another network sends its ingredients straight into that network. What the
  small network makes goes back into the Provider, for example with an Export Bus.

Cables join an Interface like any device, so keep the Storage Bus between the two networks.

### Hoppers and pipes

Hoppers, droppers and the pipes of other mods reach into bloodnet's blocks:

| Block | From | What |
|---|---|---|
| Drive | every side but the front | storage cells in and out |
| IO Port | top and bottom in, the other sides out | cells to work on, and cells that are done |
| Spatial IO Port | every side | a spatial cell in, and out once the port has used it |
| Generator | every side | fuel in, the bucket of burnt lava out |
| Wireless Access Point | every side | Wireless Boosters in and out |
| Interface | every side; a flat one its own | what it keeps out, anything in |
| Pattern Provider | every side; a flat one its own | anything in: it goes to the network, and counts as the result a lock waits for |
| Assembler | every side | what its own pattern needs in, one item in each square; what it made out |
| Fabrication line | every side of every machine | ingredients and masks in, finished dies out; optics only by hand |
| Mask Writer | every side | blanks and the circuits of the chosen design in, finished masks and optics out |

### Crafting jobs

What you order is made from scratch, even when there is some of it in storage. For each ingredient the network goes
through four steps:

1. **Stored first.** It takes the item on the pattern out of storage. If the pattern allows substitutes, it goes on with
   the substitute there is most of, then the next. One craft may mix them.
2. **Then made.** All patterns for the item or a substitute stand in one list. The Provider with the higher priority comes
   first, and at the same priority the item itself comes before a substitute. Each pattern is used as often as its
   ingredients last, and the next one makes the rest.
3. **Then called for.** What is still lacking, a Level Emitter with a Crafting Card can call for, from a farm for example.
4. **Else missing.** The job shows what is missing, and cannot start.

The size of a job is that of the storage cell one would need for everything that goes through it: what comes out of
storage, all that is made on the way and what is called for. Each kind of item takes 8 bytes, and a byte more for every 8
items. Sixty-four sticks from logs take 37 bytes: 9 for the 8 logs, 12 for the 32 planks and 16 for the sticks. How many
crafts that takes makes no difference. The Crafting Storage of a CPU has to be at least that large.

### Pattern Providers

- **Lock** keeps it from handing out the next craft: while redstone is on, while it is off, until the next
  redstone pulse, or until the result of the last craft is out of the machine again.
- **Sends to** picks one side. The Provider then hands out only there, and does not connect to a network on that
  side. Results still come back from every side.
- A flat Provider works with the one thing it sits against. It does not pass the network on, so an
  Assembler there needs a cable on another side.

### Assemblers that work alone

Put a pattern into the slot of an Assembler and it takes no more work from Pattern Providers. Hoppers, Export
Buses or you put in the ingredients, and it pushes what it makes into any chest, machine or Provider beside it.
It needs a network for the energy only.

### Making chips

Every machine of a network has circuits in it, and circuits are made on silicon wafers. A **Lithography Machine**, an
**Etcher** and a **Deposition Chamber** side by side, looking the same way, are one machine: a fabrication line. A
wafer is exposed through a mask, etched and covered with metal, once for each layer of its circuit, and comes out as dies.

The smallest line needs no circuit, and no Controller either:

1. Put a Lithography Machine, an Etcher and a Deposition Chamber in a row, in any order, and a Generator with coal
   in it against one of them. A Mask Writer goes next to that, or anywhere on the network.
2. Craft a Blank Mask, put it into the Mask Writer and choose the Logic Mask. In a minute it is done. Put it into the
   Lithography Machine. It is never used up.
3. Smelt quartz into Silicon. Eight of it in a ring make a boule, and a stonecutter cuts that into four Silicon Wafers.
4. Put wafers, copper ingots, Etchant and redstone into any machine of the line. One of each makes two Logic Dies.
5. Craft a die and a Chip Carrier into a Logic Circuit.

| Circuit | Its mask lays | Goes into |
|---|---|---|
| Logic | redstone | Controller, Crafting CPU, Assembler; Crafting, Fuzzy and Inverter Cards |
| Memory | quartz | Drive, Cell Workbench, IO Port, storage of 1k and 4k, View Cell, Memory Card, Spatial Cell 2, Capacity Card |
| Routing | iron ingot | Import, Export, Storage and Toggle Buses; Equal Distribution and Overflow Destruction Cards |
| Interface | glowstone dust | Terminals, Dashboard, Interface, Pattern Provider |
| Power | coal | Energy Acceptor, Energy Cells, Passive Generator, Energy Card |
| Sensor | amethyst shard | Level Emitters, Storage Monitor, Redstone Card |

The Spatial IO Port and the Network Bridge take Logic Circuits too, until there are finer optics for them.

**One circuit opens the next.** Every mask but the first costs circuits you made before. Choose the design in the Mask
Writer, then put them in with the blank. They are used up when the mask is done. When you choose another design, those it
does not cost come back to you.

| The Mask Writer makes | On | For | Dies up to here |
|---|---|---|---|
| Logic Mask | Blank Mask | nothing else | 0 |
| Memory Mask, Power Mask | Blank Mask | 8 Logic each | 8, or 16 for both |
| Interface Mask, Routing Mask | Blank Mask | 8 Memory and 8 Power each | 32, or 48 for both |
| Sensor Mask | Blank Mask | 8 Interface and 8 Routing | 64 |
| Radio Mask | Blank Mask | 8 Power and 8 Sensor | 80 |
| Projection Optics | Block of Gold | 16 Logic and 16 Sensor | 96 |

All eight take 112 dies: 28 minutes of the smallest line, or 15 of one that grows as soon as it can (see below). The Mask
Writer needs another minute for each.

**Projection.** Click any machine of a line with Projection Optics in hand, or put them in on its screen. The ones that were
in it come back to you. The line then makes circuits of two layers. They need two masks in the line at once, and gold ingots
in place of copper:

| Circuit | Wafer | Masks, the lowest layer first | Goes into |
|---|---|---|---|
| Radio Circuit | Quartz Wafer | Radio (lays an ender pearl), Power | Wireless Access Point |
| Dense Memory | Silicon Wafer | Memory, Routing | Storage of 16k, 64k and 256k, Spatial Cells 16 and 128 |
| Advanced Processor | Silicon Wafer | Logic, Memory | Co-Processor, P2P Tunnel, Pattern Access Terminal, Acceleration Card |

A stonecutter cuts a Block of Quartz into two Quartz Wafers. The circuits of one layer still take copper, and now give four
dies from each wafer.

**Speed and energy.** Exposing takes ten seconds, etching twenty and depositing thirty, so the first dies come out after a
minute. The slowest stage sets the pace, so more Etchers and Deposition Chambers make a line faster, until one Lithography
Machine can go no faster:

| Lithography Machine, Etchers, Deposition Chambers | Power Circuits in it | Dies a minute |
|---|---|---|
| 1, 1, 1 | 0 | 4 |
| 1, 1, 2 | 8 | 6 |
| 1, 2, 2 | 16 | 8 |
| 1, 2, 3 | 24 | 12 |

Every Etcher and Deposition Chamber after the first of its kind takes **8 Power Circuits** before it works. Click the line
with them in hand, or put them in on its screen. Until then those machines stay dark, and the line runs without them. The
circuits are not used up: you can take them out on the screen, and they drop when the Lithography Machine is broken. The
stage that holds the line up gets the first ones.

With Projection Optics a wafer of one layer gives twice as many. One of two layers takes twice as long and gives two dies.

A layer costs 5,000 BU with Contact optics: 2,000 to expose, 1,000 to etch and 2,000 to deposit. With Projection exposing
costs 10,000. A mask costs 3,000 BU, and so do optics. One Generator runs a line of six; with Projection it takes two, or
one with two Acceleration Cards. A line takes one channel, however long it is, and has room for 16 machines, 9 masks and 64 of
each ingredient. Two Lithography Machines in one row are one too many: neither works until one is moved.

**Automation.** Every machine of a line is a way in and out of all of it.

- **Pattern Providers**: write a processing pattern of one wafer, one copper ingot, one Etchant and one redstone that gives
  two Logic Dies, and put it into a Provider that touches the line. The dies go back into the Provider by themselves. Boules,
  Etchant, Chip Carriers and the finished circuits are crafting patterns for an Assembler, and wafers a stonecutting
  pattern. A pattern for Etchant takes the water out of the network's fluids. Without any it takes a full bucket, and the
  empty one comes back.
- **Hoppers**, pipes and buses put ingredients and masks in from every side and take finished dies out. Masks and
  ingredients stay in. Optics and the Power Circuits for more machines go in and out only by hand. A Mask Writer takes blanks and the circuits of the chosen design.
- **Interfaces** beside a line hand it what they are set to keep, and take the dies.
- With masks of several circuits in it a line makes whatever its ingredients are for, in turns. Its screen can also set it to one.

### Adding circuits

Masks and circuits are recipe files, bloodnet's own too, so any mod or data pack can add some, take one away or change it.
They go into `data/<namespace>/marrow_recipe/`. Do not put them into `recipe/`: Minecraft does not know these types,
and a data pack with an unknown type there keeps the whole world from loading.

What a Mask Writer writes, here in `data/addon/marrow_recipe/mask_clock.json`:

```json
{
  "type": "bloodnet:mask",
  "design": "addon:clock",
  "blank": "bloodnet:blank_mask",
  "lays": "minecraft:gold_nugget",
  "costs": [{ "id": "bloodnet:lattice", "count": 8 }],
  "result": { "id": "addon:mask_clock" }
}
```

| Field | What it is |
|---|---|
| `design` | The name of the picture on the mask. Circuits ask for it by this name. Each design has one mask. |
| `blank` | The item that is written on. |
| `lays` | The item that a line takes one of for every layer made with this mask. |
| `costs` | What the Mask Writer uses up for one besides the blank: up to 2 different items, 1 to 64 of each, 1 without a `count`. Without this field it is nothing. |
| `result` | The mask, always one. Its item should not stack. |

What a line makes, here in `data/addon/marrow_recipe/die_clock.json`:

```json
{
  "type": "bloodnet:lithography",
  "wafer": "bloodnet:silicon_wafer",
  "metal": "minecraft:copper_ingot",
  "optics": "contact",
  "layers": ["addon:clock", "bloodnet:logic"],
  "result": { "id": "addon:die_clock", "count": 2 }
}
```

| Field | What it is |
|---|---|
| `wafer` | The item that goes in, one for each time. |
| `metal` | The item that a line takes one of for every layer. One Etchant for every layer comes on top. |
| `optics` | The plainest optics that will do: `contact`, `projection`, `deep_uv` or `extreme_uv`. With finer ones the same wafer gives twice as many dies for each step. |
| `layers` | The designs, the lowest layer first: 1 to 16, of up to 9 different ones. One may come several times. |
| `result` | The die, 1 to 8 from one wafer; 1 without a `count`. Each die has one recipe. |

This clock takes two layers, so one wafer, two copper, two Etchant, a gold nugget and a redstone. A crafting recipe of the
usual kind then turns the die into the circuit. The mask, the die and the circuit are new items, so they need a mod; a data
pack alone can use items that exist.

Optics have a file too, so a data pack can change what they cost. This is bloodnet's own,
`data/bloodnet/marrow_recipe/optics_projection.json`:

```json
{
  "type": "bloodnet:optics",
  "optics": "projection",
  "blank": "minecraft:gold_block",
  "costs": [{ "id": "bloodnet:lattice", "count": 16 }, { "id": "bloodnet:circuit_sensor", "count": 16 }],
  "result": { "id": "bloodnet:optics_projection" }
}
```

`blank` and `costs` are as for a mask. The `result` has to be the item bloodnet has for these optics; new ones cannot be added.

- Deep UV and Extreme UV are not in the game yet. A circuit may already name them, and waits until they are.
- See that nothing costs what it is needed for: a mask that costs its own circuit can never be written.
- A file with the same name as one of a mod stands in for it: `data/bloodnet/marrow_recipe/die_logic.json` changes the Logic
  Die. One of any other type takes it away.
- Items are written out; tags do not work here. Silicon for other recipes is in the item tag `c:silicon`, and any mod's
  silicon makes a boule.
- A mod in the pack may use `marrow:conditions`, `neoforge:conditions` or `forge:conditions`. In a data pack nobody
  looks at them, so a file that has some is left out.
- A field that is not known makes a file count for nothing, so a typing error does not go by unseen. One that starts with `_` is a remark.

The files are read when a world is opened and after `/reload`. The log then says how many masks, circuits and sets of optics there are, and
names every file that was left out, with the reason.

### Wireless

Hang a Wireless Access Point on a cable or a machine. It reaches 16 blocks, and 8 more with each of up to
64 Wireless Boosters in it, for more energy. Use a Wireless Terminal on it to link the two, and on
an Energy Cell or an Energy Acceptor to charge it. Then use it in the air to open the network's
Terminal. It has View Cell slots of its own. Two Energy Cards fit in it, and each adds another 1,600,000 BU to its battery. The farther away you are, the faster its battery drains. When it does not open, it says why.

### Spatial storage

1. Lay Spatial Pylons along three edges of a box that meet in one corner, and join them to a network
   with a Spatial IO Port. The box is what is between them. More pylons on the other edges and sides
   make it cheaper, until there are two for every block of its width, height and depth.
2. Put a spatial cell into the port: it takes up to 2, 16 or 128 blocks on a side.
3. Lift. Blocks, what is in them, animals and loose items go into the cell. So do bloodnet's own
   machines and cables, with their parts, facades, tunnels, storage cells, patterns and crafting
   jobs. The port shows a small model of it all.
4. Carry the cell to any port, turn the piece, move the box that shows where it lands, and set it
   down. Swap does both at once with a piece of the same size.

Lifting a house takes four to five seconds and setting it down just over one. The world stands still
for about one second of each. The game saves several times during a move, and each time it writes
every dimension, so the stop grows with how much of the world is not saved yet. It also grows with
the piece: a full cube of 32 blocks a side stands still for about one and a half seconds, and one of
64 for four. All mods together get four such saves in four seconds, so a move may wait for its turn.

All of its energy has to be there up front. It is called off, with the reason, when something is in
the way, when someone stands in the box, when half a door, bed or Crafting CPU is outside it, or when
a block cannot be moved: portals, bedrock, spawners, command, structure and jigsaw blocks, and blocks
of other mods. The same goes for a server that does not save, as after `/save-off`, and for an
operator who lets time run with `/tick unfreeze` or `/tick sprint`; late in a move, it is finished
instead. Who steps into the box during a move has two seconds to leave it again. When a move is
called off, nothing was moved, and the energy is back.

None of this runs a game command, so the mod does not ask for `.Host`, the right to do anything.

The pieces lie in the world itself, far from everything: from x and z 29,000,000 on, at y 190 in the
Overworld and 128 in the Nether and the End, 160 blocks from one to the next. Only what is being moved is
loaded there. A place is used once, and what was set down leaves its last copy behind. Do not build there.

### The settings file

`config/bloodnet.bcfg` in the game folder holds the numbers a pack maker may want to change. It is written with
the usual values the first time a world is opened, and read again each time one is.

| Entries | What they set |
|---|---|
| `channels` | `default`, `x2`, `x3`, `x4` or `infinite` |
| `energy.` | FE for one BU, how much everything uses, what Generators make, what a tick of fuel is worth, the tax of an energy tunnel |
| `wireless.` | Range, what a booster adds and uses, battery and energy use of Wireless Terminals |
| `speed.` | Ticks between two turns of a bus, ticks for one craft in an Assembler without cards (with cards it is less in proportion), items an IO Port moves in a tick |
| `spatial.` | Energy for a spatial move |

An entry that cannot be read stays in the file, counts as the usual value, and is reported in the log.

## Design pillars

Dynamic network bandwidth, configurable storage allocation, reusable production definitions,
distributed computing, federated networks, full production observability, in-game network
diagnostics, customizable dashboards.

Networks follow AE2's channels for now: they limit how many devices a cable serves, not how much
moves through it. Managed networking, with switches and server racks, and federation come later.
[AE2_COMPARISON.md](AE2_COMPARISON.md) lists what is there and what is missing, feature by feature.
[AE2_PARITY.md](AE2_PARITY.md) goes through every block, part and item of AE2 and says what is missing for full parity.

## Layout

| Path | What it is |
|---|---|
| `mods/bloodnet/` | The mod. `lib.blood` holds the hooks; `*_tests.blood` the tests. |
| `mods/bloodnet/assets`, `data` | Generated models, textures, block states, names, drops, recipes. |
| `tools/art/` | The art: `blocks.py` builds every model from boxes, `paint.py` paints them. |
| `tools/gen_assets.py` | Writes `assets`, `data` and `looks_gen.blood` from the art. |
| `tools/fab_data.py` | The recipes and tooltips of chip making. |
| `tools/check_recipes.py` | Checks in a second that every item can be got from nothing and that no two recipes clash. `--cost` says what things take, `--steps` in which order masks can be had and how long the way to each is. |
| `tools/preview_models.py` | Renders the models without the game: every part, assembled networks (`--scenes`), inventory icons (`--icons`), and a check for sides that would flicker (`--check`). |
| `scripts/` | `env.ps1` (shell setup), `play.ps1` (build and launch), `get_minecraft.py` (fetches Minecraft from Mojang), `build-marrow.ps1` (builds Marrow inside its own checkout). |
| `build/`, `game/` | Build output and the game folder. Not tracked. |

The models are ordinary Java block-model JSON, so Blockbench opens them, but the source of truth
is `tools/art/blocks.py`: edit there and run `python tools/gen_assets.py`.

## Daily loop

```powershell
. .\scripts\env.ps1                              # once per shell
marrow test mods\bloodnet --all-reaching         # tests, no game needed
python tools\gen_assets.py                       # after changing the art or a recipe
python tools\check_recipes.py                    # after changing a recipe
.\scripts\play.ps1 -Build -World bloodnet        # rebuild the pack and start the game
marrow dev mods\bloodnet --game-dir .\game       # or, with the game running: reload on every save
```

`marrow dev` swaps the code in the running game within seconds, and networks carry on. New blocks,
items and models need a restart.

The first start fetches Minecraft 26.4.1 from Mojang and checks every file. The game cannot save
in a path of 260 characters or more, and gives no error, so `play.ps1` keeps the folder of a deep
checkout in a short place and makes `game` a link to it.

## How blocks change shape

Each side a block can link on is a true-or-false block-state property, and the block state file
adds an arm or hookup model for each one that is true. A cable linked on exactly two opposite
sides swaps its joint for a straight piece. Nothing grows a part towards a screen; a screen
brings its own plug.

Marrow lets a mod set a block only by the game's state number. `shapes.blood` asks the game, by
name, where the states of each bloodnet block start, and works out the rest from the order of the
properties. The same numbers hang a screen: Marrow turns a new block towards the player, and one
tick later bloodnet turns a screen to the face that was clicked, which the place event reports.

One limit follows from it:

- A block that reaches the world without being placed by hand (a command, a structure) joins the
  network and gets its parts when it is first right-clicked.

## Known gaps

- Items with enchantments, damage or a name can be stored, but patterns and the Crafting Terminal take
  plain items only.
- A cable piece that holds parts looks darker than the plain cable beside it.
- With View Bobbing on, what bloodnet draws itself slides while walking on Marrow before 0.3.12. Newer
  versions have it fixed.
- The game replaces its file `level.dat` at every save, and a move saves several times. After a
  crash in that very millisecond the game says "Failed to load world". Choose "Attempt to Restore": the
  world comes back, and the move with it, whole.
- When a piece with animals is set down, a crash within about a millisecond, while the game writes its
  animals, can lose some of them.
- A Memory Card forgets its link when the world is left; the links of the tunnels stay.
- There are no light or redstone tunnels.
- Federation is not written.
- A cable's outline and collision box is its core only; the arms are not part of it.
- Most items in the inventory show only their name; cells and the items of chip making say more. The look-at
  label covers placed blocks.
- Deep UV and Extreme UV optics come later. Until then, what they are meant for takes circuits of Projection or Logic Circuits.
- Singleplayer only: `play.ps1` uses an offline profile, and the mod keeps one world's state.
