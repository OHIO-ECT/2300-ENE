"""
Part 2 floor plan: a 170 ft x 96 ft single-story office + light-manufacturing
building. The office wing (west, fx 0-66) is finished space with drywall
partitions; the shop (east, fx 66-170) is an open high-bay separated from the
office by a tilt-up concrete demising wall.

      0        26      46    66                                          170
   0  +--------+-------+-----+---+----------+------------------+----------+
      | Lobby  | Conf  | IDF |   | Tool Crib|                  |  Paint   |
  18  |        +-------+-----+   +----------+                  |  Booth   |
      |        | Recep | Brk |   |                             |          |
  32  +--------+-------+     | D |            SHOP FLOOR                  |
      |                +-----+ E |          [ steel racking ]             |
      |  Open Office   |Offc | M |                             +----------+
  70  +----------------+-----+ I |                             | Compress |
      |    Corridor          | S |                             |          |
  78  +-------+------+-------+ E |                             |          |
      | Rest  | Stor | Ship  |   |                             |          |
  96  +-------+------+-------+---+-----------------------------+----------+

Coordinates are in FEET, local to the building's northwest interior corner.
"""

OX, OY = 12.0, 20.0          # plan origin offset, in feet, into canvas space

W, H = 170.0, 96.0
OFFICE_X1 = 66.0             # the concrete demising wall


def P(fx, fy):
    """Local plan feet -> absolute feet (what enelib converts to pixels)."""
    return (fx + OX, fy + OY)


# ---------------------------------------------------------------------------
# Rooms
# ---------------------------------------------------------------------------

ROOMS = [
    ("Lobby",                0,  0,  26, 32, "yellow"),
    ("Conference",          26,  0,  46, 18, "blue"),
    ("Reception",           26, 18,  46, 32, "yellow"),
    ("IDF / Server Room",   46,  0,  66, 18, "gray"),
    ("Break Room",          46, 18,  66, 38, "orange"),
    ("Open Office",          0, 32,  46, 70, "blue"),
    ("Private Offices",     46, 38,  66, 70, "purple"),
    ("Corridor",             0, 70,  66, 78, "green"),
    ("Restrooms",            0, 78,  18, 96, "teal"),
    ("Storage",             18, 78,  34, 96, "gray"),
    ("Shipping Office",     34, 78,  66, 96, "green"),

    ("Shop Floor",          66,  0, 170, 96, "gray"),
    ("Tool Crib",           74,  0,  94, 20, "purple"),
    ("Paint Booth",        140,  4, 164, 28, "pink"),
    ("Compressor / Dust",  148, 64, 170, 88, "purple"),
]


# ---------------------------------------------------------------------------
# Walls
# ---------------------------------------------------------------------------

WALLS = [
    # --- building envelope: north --------------------------------------------
    ("concrete", [(0, 0), (3, 0)]),
    ("glass",    [(3, 0), (23, 0)]),                  # lobby storefront
    ("concrete", [(23, 0), (30, 0)]),
    ("glass",    [(30, 0), (42, 0)]),                 # conference window
    ("concrete", [(42, 0), (96, 0)]),
    ("glass",    [(96, 0), (106, 0)]),                # shop clerestory
    ("concrete", [(106, 0), (116, 0)]),
    ("glass",    [(116, 0), (126, 0)]),               # shop clerestory
    ("concrete", [(126, 0), (170, 0)]),

    # --- envelope: west -------------------------------------------------------
    ("concrete", [(0, 0), (0, 4)]),
    ("glass",    [(0, 4), (0, 16)]),                  # lobby entry
    ("concrete", [(0, 16), (0, 40)]),
    ("glass",    [(0, 40), (0, 64)]),                 # open office windows
    ("concrete", [(0, 64), (0, 96)]),

    # --- envelope: south ------------------------------------------------------
    ("concrete", [(0, 96), (36, 96)]),
    ("glass",    [(36, 96), (48, 96)]),               # shipping office window
    ("concrete", [(48, 96), (96, 96)]),
    ("brick",    [(96, 96), (116, 96)]),              # dock door (steel)
    ("concrete", [(116, 96), (126, 96)]),
    ("brick",    [(126, 96), (146, 96)]),             # dock door (steel)
    ("concrete", [(146, 96), (170, 96)]),

    # --- envelope: east -------------------------------------------------------
    ("concrete", [(170, 0), (170, 30)]),
    ("brick",    [(170, 30), (170, 48)]),             # dock door (steel)
    ("concrete", [(170, 48), (170, 96)]),

    # --- demising wall, office <-> shop (tilt-up concrete) --------------------
    ("concrete", [(66, 0), (66, 42)]),
    ("wood",     [(66, 42), (66, 46)]),               # personnel door
    ("concrete", [(66, 46), (66, 84)]),
    ("brick",    [(66, 84), (66, 94)]),               # steel rollup to shipping
    ("concrete", [(66, 94), (66, 96)]),

    # --- office interior partitions ------------------------------------------
    ("drywall", [(26, 0), (26, 24)]),                 # lobby / conference
    ("drywall", [(26, 30), (26, 32)]),                #   (lobby opening 24-30)
    ("drywall", [(26, 18), (46, 18)]),                # conference / reception
    ("drywall", [(46, 0), (46, 8)]),                  # reception / IDF
    ("wood",    [(46, 8), (46, 11)]),                 # IDF door
    ("drywall", [(46, 11), (46, 18)]),
    ("drywall", [(46, 18), (46, 38)]),                # break room west wall
    ("drywall", [(46, 18), (66, 18)]),                # IDF / break room
    ("drywall", [(0, 32), (20, 32)]),                 # lobby / open office
    ("drywall", [(26, 32), (34, 32)]),
    ("drywall", [(40, 32), (46, 32)]),                #   (openings 20-26, 34-40)
    ("drywall", [(46, 38), (66, 38)]),                # break room / offices
    ("drywall", [(46, 38), (46, 70)]),                # open office / offices
    ("drywall", [(46, 46), (66, 46)]),                # office demising
    ("drywall", [(46, 54), (66, 54)]),
    ("drywall", [(46, 62), (66, 62)]),

    ("drywall", [(0, 70), (14, 70)]),                 # corridor north wall
    ("drywall", [(20, 70), (40, 70)]),                #   (openings 14-20, 40-46)
    ("drywall", [(46, 70), (52, 70)]),
    ("wood",    [(52, 70), (55, 70)]),
    ("drywall", [(55, 70), (66, 70)]),

    ("drywall", [(0, 78), (10, 78)]),                 # corridor south wall
    ("wood",    [(10, 78), (13, 78)]),                # restroom door
    ("drywall", [(13, 78), (24, 78)]),
    ("wood",    [(24, 78), (27, 78)]),                # storage door
    ("drywall", [(27, 78), (42, 78)]),
    ("drywall", [(46, 78), (66, 78)]),                #   (shipping opening 42-46)
    ("drywall", [(18, 78), (18, 96)]),                # restrooms / storage
    ("drywall", [(34, 78), (34, 96)]),                # storage / shipping

    # --- shop: tool crib (cinder block) --------------------------------------
    ("concrete", [(74, 0), (74, 20)]),
    ("concrete", [(74, 20), (94, 20)]),
    ("concrete", [(94, 0), (94, 10)]),
    ("wood",     [(94, 10), (94, 14)]),               # tool crib door
    ("concrete", [(94, 14), (94, 20)]),

    # --- shop: paint booth (sealed steel + block enclosure) ------------------
    ("concrete", [(140, 4), (140, 14)]),
    ("wood",     [(140, 14), (140, 18)]),             # booth door
    ("concrete", [(140, 18), (140, 28)]),
    ("concrete", [(140, 4), (164, 4)]),
    ("concrete", [(164, 4), (164, 28)]),
    ("concrete", [(140, 28), (164, 28)]),

    # --- shop: compressor / dust collection room -----------------------------
    ("concrete", [(148, 64), (148, 72)]),
    ("wood",     [(148, 72), (148, 76)]),             # equipment room door
    ("concrete", [(148, 76), (148, 88)]),
    ("concrete", [(148, 64), (170, 64)]),
    ("concrete", [(148, 88), (170, 88)]),

    # --- shop: steel pallet racking (20 ft, loaded - blocks like a wall) -----
    ("concrete", [(108, 24), (108, 72)]),
    ("concrete", [(108, 72), (136, 72)]),
]


# ---------------------------------------------------------------------------
# RF obstructions and noise sources. Coordinates are the icon CENTER.
# ---------------------------------------------------------------------------

RFOS = [
    ("CNC-1",   86, 44, "CNC mill (steel enclosure)"),
    ("CNC-2",   86, 64, "CNC lathe (steel enclosure)"),
    ("Press",  106, 84, "60-ton press"),
    ("Welder", 132, 38, "weld cell + curtain"),
    ("Oven",   134, 62, "cure oven"),
]

RFJS = [
    # Broadband RF noise, not an obstruction - extra transmit power will not
    # buy coverage here; the fix is AP placement.
    ("Induction", 124, 88, "induction heater (broadband RF noise)", 2),
]


# ---------------------------------------------------------------------------
# Survey points
# ---------------------------------------------------------------------------

SURVEY = [
    ("S1",  13,  16, "Lobby"),
    ("S2",  36,   9, "Conference"),
    ("S3",  22,  52, "Open Office"),
    ("S4",  56,  58, "Private Offices"),
    ("S5",  50,  87, "Shipping Office"),
    ("S6",  84,  10, "Tool Crib"),
    ("S7",  76,  42, "Shop - west aisle"),
    ("S8", 122,  16, "Shop - north bay"),
    ("S9", 120,  54, "Shop - center bay"),
    ("S10", 80,  88, "Shop - south aisle"),
    ("S11", 156, 44, "Shop - far east aisle"),
    ("S12", 158, 76, "Compressor room"),
]
