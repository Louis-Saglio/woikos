"""Scenes of the art preview: people at work, in a fight, on the move (`preview.py --scene work`).

A static `actor|...` entity only ever shows its idle animation. To see what
the actor files of Woikos' people are for (walk, gather, build, fight, carry),
a scene puts *real units* on the map: vanilla's templates (a citizen, a
spearman, a slinger: they bring UnitAI, a gatherer and a weapon) with only the
actor replaced by the one under test, next to what they work on (a tree,
a bush, a stone, a field, a house foundation, a flock) and, for fights, a
harmless dummy of the second player. The director (gui/session/.../director.js)
then gives orders when a shot starts and the screenshot is taken a few
seconds later.

A scene is `(items, shots, templates, players)`: map entities, camera shots
with orders, the generated templates (name → XML) and the number of players.
"""

import math
from dataclasses import dataclass


CENTRE = 256.0
SPACING = 40.0  # metres between stations: a station is out of the others' view

PARENTS = {
    "worker": "units/brit/support_female_citizen",  # gatherer, builder, dagger
    "melee": "units/brit/infantry_spearman_b",
    "ranged": "units/brit/infantry_slinger_b",
}

DUMMY = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="units/brit/infantry_spearman_b">
  <Attack disable=""/>
  <Health><Max>1000000</Max></Health>
</Entity>
"""


def template_xml(parent: str, actor: str) -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<Entity parent="{parent}">
  <Health><Max>1000000</Max></Health>
  <ResourceGatherer><BaseSpeed>4</BaseSpeed></ResourceGatherer>
  <VisualActor><Actor>{actor}</Actor></VisualActor>
</Entity>
"""


@dataclass
class Station:
    """One unit, what it works on, and how to look at it."""

    actor: str  # under art/actors
    kind: str  # key of PARENTS
    order: str  # gather | attack | repair | walk
    target: str | None = None  # template of the thing it works on (placed 3 m away), or None
    offset: tuple[float, float] = (3.0, 0.0)  # the target's offset from the unit (x, z), metres
    name: str = ""  # shot name suffix
    settle: int = 6000
    zoom: float = 15.0
    pitch: float = 24.0
    yaw: float = 0.0
    late: int | None = None  # a second shot this many ms later (carrying what was gathered)
    walk_to: tuple[float, float] | None = None
    foe: bool = False  # a dummy of player 2 as the target


def build(
    stations: list[Station],
    limit: int | None = None,
    first_x: float = 120.0,
    z: float = CENTRE,
    spacing: float = SPACING,
):
    stations = stations[:limit]
    items, shots, templates = [], [], {}
    players = 1
    # Textures are converted by the engine in the background when first seen: look at every station
    # from far away first (shot names starting with "_" are not photographed), or the first shots
    # show the engine's placeholder texture, tinted with the player's colour.
    span = (len(stations) - 1) * spacing
    shots.append(
        {
            "name": "_warmup",
            "x": first_x + span / 2,
            "z": z,
            "height": 0,
            "yaw": 0,
            "pitch": 40,
            "zoom": span + 100,
            "settle": 9000,
        }
    )
    for i, st in enumerate(stations):
        stem = st.actor.removeprefix("units/woikos/").replace("/", "_").removesuffix(".xml")
        template = f"art_preview/{stem}_{st.kind}"
        templates[template] = template_xml(PARENTS[st.kind], st.actor)
        x = first_x + i * spacing
        unit_tag = f"u{i}"
        # Facing the camera (which looks along +Z): rotation pi.
        items.append({"template": template, "x": x, "z": z, "angle": math.pi, "player": 1, "tag": unit_tag})
        target_tag = None
        if st.foe:
            players = 2
            templates["art_preview/dummy"] = DUMMY
            target_tag = f"t{i}"
            items.append(
                {
                    "template": "art_preview/dummy",
                    "x": x + st.offset[0],
                    "z": z + st.offset[1],
                    "angle": 0.0,
                    "player": 2,
                    "tag": target_tag,
                }
            )
        elif st.target:
            target_tag = f"t{i}"
            items.append(
                {
                    "template": st.target,
                    "x": x + st.offset[0],
                    "z": z + st.offset[1],
                    "angle": 0.0,
                    "player": 1 if "structures" in st.target or "foundation" in st.target else 0,
                    "tag": target_tag,
                }
            )
        order: dict = {"unit": unit_tag, "type": st.order}
        if target_tag:
            order["target"] = target_tag
        if st.order == "walk":
            wx, wz = st.walk_to or (x + 12.0, z)
            order.update({"x": wx, "z": wz})
        mid = ((x + (x + st.offset[0] if target_tag else x)) / 2, z + (st.offset[1] / 2 if target_tag else 0))
        # The engine keeps the camera's pivot on the ground, so a person (1.7 m) would stand with the feet at
        # the centre of the picture: push the pivot away along the view direction to bring the torso there.
        shift = 0.12 * st.zoom
        yaw = math.radians(st.yaw)
        base = {
            "x": mid[0] + shift * math.sin(yaw),
            "z": mid[1] + shift * math.cos(yaw),
            "height": 0.0,
            "yaw": st.yaw,
            "pitch": st.pitch,
            "zoom": st.zoom,
        }
        shots.append({**base, "name": f"{st.name or st.order}_{stem}", "orders": [order], "settle": st.settle})
        if st.late:
            shots.append({**base, "name": f"{st.name or st.order}_{stem}_late", "settle": st.late})
    return items, shots, templates, players


W = "units/woikos/"
SCENES = {
    # Every kind of work, one station each.
    "work": lambda n=None: build(
        [
            Station(W + "lbk/axe_male.xml", "worker", "gather", "gaia/tree/oak", name="tree", late=9000, settle=5000),
            Station(
                W + "lbk/unarmed_female.xml",
                "worker",
                "gather",
                "gaia/fruit/berry_01",
                (2.5, 0.0),
                name="fruit",
                settle=5000,
            ),
            Station(
                W + "lbk/unarmed_male.xml",
                "worker",
                "gather",
                "gaia/rock/alpine_small",
                (2.5, 0.0),
                name="stone",
                settle=5000,
            ),
            Station(
                W + "lbk/adze_female.xml",
                "worker",
                "gather",
                "structures/brit/field",
                (0.0, 8.0),
                name="farm",
                settle=5000,
                zoom=18,
            ),
            Station(
                W + "lbk/adze_male.xml",
                "worker",
                "repair",
                "foundation|structures/brit/house",
                (4.0, 0.0),
                name="build",
                settle=5000,
                zoom=16,
            ),
            Station(
                W + "forager_female.xml",
                "worker",
                "gather",
                "gaia/fruit/berry_01",
                (2.5, 0.0),
                name="fruit",
                settle=5000,
            ),
        ],
        n,
    ),
    # Fights: melee against a dummy, ranged against a dummy.
    "fight": lambda n=None: build(
        [
            Station(
                W + "lbk/axe_male.xml", "melee", "attack", offset=(1.4, 0.0), foe=True, name="axe", settle=4000, zoom=10
            ),
            Station(
                W + "lbk/adze_female.xml",
                "melee",
                "attack",
                offset=(1.4, 0.0),
                foe=True,
                name="adze",
                settle=4000,
                zoom=10,
            ),
            Station(
                W + "lbk/bow_male.xml",
                "ranged",
                "attack",
                offset=(0.0, 14.0),
                foe=True,
                name="bow",
                settle=4000,
                zoom=16,
                yaw=90,
            ),
            Station(
                W + "forager_male.xml",
                "ranged",
                "attack",
                offset=(0.0, 14.0),
                foe=True,
                name="bow",
                settle=4000,
                zoom=16,
                yaw=90,
            ),
        ],
        n,
    ),
    # Walking: the movement animations of the idle poses with and without a bow.
    "walk": lambda n=None: build(
        [
            Station(
                W + "lbk/unarmed_female.xml",
                "worker",
                "walk",
                name="walk",
                settle=2500,
                zoom=9,
                yaw=90,
                walk_to=(140.0, CENTRE - 14.0),
            ),
            Station(
                W + "lbk/bow_male.xml",
                "worker",
                "walk",
                name="walk",
                settle=2500,
                zoom=9,
                yaw=90,
                walk_to=(180.0, CENTRE - 14.0),
            ),
            Station(
                W + "forager_female.xml",
                "worker",
                "walk",
                name="walk",
                settle=2500,
                zoom=9,
                yaw=90,
                walk_to=(220.0, CENTRE - 14.0),
            ),
            Station(
                W + "lbk/child_male.xml",
                "worker",
                "walk",
                name="walk",
                settle=2500,
                zoom=9,
                yaw=90,
                walk_to=(260.0, CENTRE - 14.0),
            ),
        ],
        n,
    ),
}
