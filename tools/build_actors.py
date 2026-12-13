#!/usr/bin/env python3
"""Write the actor and variant XML of Woikos' people (mod/art/actors/units/woikos, art/variants/woikos).

    tools/build_actors.py

A person is a vanilla skeletal citizen (mesh and animations of 0 A.D., so walking,
gathering, building, fighting and dying all keep working) dressed by Woikos
textures (tools/build_skins.py) and holding Woikos props (tools/blender/lbk_tools.py).
Most of every actor is the same list of animation variants, so the files are
generated from the tables below rather than maintained by hand; the output is
committed (the game needs it) and a rebuild leaves `git status` clean.

Actor contract (the {phenotype} is substituted by the engine from Identity/Phenotype):

    units/woikos/lbk/{unarmed,bow,axe,adze,child}_{male,female}.xml   farmers
    units/woikos/forager_{male,female}.xml                            hunter-gatherers

How the vanilla animation machinery is reused (see docs/ART.md):

- A variant group per concern: body (mesh, head, held props), skin textures, movement
  (idle/walk/run and carrying), actions (gather, build, attack, death).
- The engine asks the actor for variants by name (`gather_tree`, `carry_wood`,
  `approach_rock`, `attack_melee`...). A variant's `<props>` replace what the unit
  holds at those attach points, so each variant that changes the tool lists the
  attach points it empties: weapon_R, weapon_L, weapon_bow, shield, shield_arm, ammo.
- Variants that do not hold a tool (death, capture, fruit and praise) are vanilla's.
"""

from collections.abc import Mapping
from pathlib import Path
from xml.sax.saxutils import quoteattr


REPO = Path(__file__).resolve().parent.parent
ART = REPO / "mod/art"
ACTORS = ART / "actors"
VARIANTS = ART / "variants/woikos/biped"

HOLD_POINTS = ("weapon_R", "weapon_L", "weapon_bow", "shield", "shield_arm", "ammo")
TOOL = "props/units/woikos/{}.xml"  # prop actors made from tools/blender/lbk_tools.py
HEAD = "props/units/heads/woikos/{}.xml"

# --------------------------------------------------------------------------- helpers


def xml_file(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + text)


def prop(point: str, actor: str = "") -> str:
    return f"<prop attachpoint={quoteattr(point)}" + (f" actor={quoteattr(actor)}" if actor else "") + "/>"


def props(held: dict[str, str]) -> str:
    """A <props> block: the given attach points hold the given actors; every other hand point is emptied."""
    lines = [prop(point, held.get(point, "")) for point in HOLD_POINTS]
    lines += [prop(point, actor) for point, actor in held.items() if point not in HOLD_POINTS]
    return "<props>\n    " + "\n    ".join(lines) + "\n  </props>"


def animation(
    file: str,
    name: str,
    speed: int = 100,
    event: float | None = None,
    id: str | None = None,
    sound: float | None = None,
) -> str:
    attrs = f"file={quoteattr(file)} name={quoteattr(name)} speed={quoteattr(str(speed))}"
    attrs += f" event={quoteattr(str(event))}" if event is not None else ""
    attrs += f" id={quoteattr(id)}" if id else ""
    attrs += f" sound={quoteattr(str(sound))}" if sound is not None else ""
    return f"<animation {attrs}/>"


def variant(name: str, animations: list[str], held: Mapping[str, str] | None) -> str:
    body = "\n    ".join(animations)
    out = f"<variant name={quoteattr(name)}>\n  <animations>\n    {body}\n  </animations>"
    if held is not None:
        out += "\n  " + props(held)
    return out + "\n</variant>\n"


# --------------------------------------------------------------------------- variants


def write_variants() -> None:
    """Tool-holding variants (gather, approach, attack) and the carrying ones, same animations as vanilla's."""
    axe, hoe, pick, knife, adze = (TOOL.format(n) for n in ("axe", "hoe", "pick", "knife", "adze"))
    walk = lambda file, speed=20: [animation(file, "Walk", speed), animation(file, "Run", speed)]  # noqa: E731
    tool_variants = {
        "approach_tree": (
            "approach_tree",
            [animation("biped/gatherer/idle_axe_01.dae", "Idle", 20), *walk("biped/gatherer/walk_axe.dae")],
            {"weapon_L": axe},
        ),
        "approach_grain": (
            "approach_grain",
            [animation("biped/gatherer/idle_hoe_01.dae", "Idle", 20), *walk("biped/gatherer/walk_hoe.dae")],
            {"weapon_R": hoe},
        ),
        "approach_rock": (
            "approach_rock",
            [animation("biped/gatherer/idle_axe_01.dae", "Idle", 20), *walk("biped/gatherer/walk_pickaxe.dae")],
            {"weapon_R": pick},
        ),
        "approach_pit": (
            "approach_pit",
            [animation("biped/gatherer/idle_axe_01.dae", "Idle", 20), *walk("biped/gatherer/walk_pickaxe.dae")],
            {"weapon_R": pick},
        ),
        "approach_meat": (
            "approach_meat",
            [animation("biped/citizen/idle_relax_m_a.dae", "Idle", 20), *walk("biped/citizen/walk_relax_m.dae")],
            {"weapon_R": knife},
        ),
        "gather_tree": (
            "gather_tree",
            [animation("biped/gatherer/gather_wood.dae", "gather_tree", 120, event=0.25)],
            {"weapon_L": axe},
        ),
        "gather_grain": (
            "gather_grain",
            [animation("biped/gatherer/farming.dae", "gather_grain", 100)],
            {"weapon_R": hoe},
        ),
        "gather_rock": (
            "gather_rock",
            [animation("biped/gatherer/gather_mine.dae", "gather_rock", 120, event=0.4)],
            {"weapon_R": pick},
        ),
        "gather_pit": (
            "gather_pit",
            [animation("biped/gatherer/gather_mine.dae", "gather_pit", 110, event=0.4)],
            {"weapon_R": pick},
        ),
        "gather_meat": (
            "gather_meat",
            [animation("biped/gatherer/gather_meat.dae", "gather_meat", 100, sound=0.0)],
            {"weapon_R": knife},
        ),
        "attack_slaughter": (
            "attack_slaughter",
            [animation("biped/gatherer/slaughter.dae", "attack_slaughter", 100, event=0.5)],
            {"weapon_R": knife},
        ),
    }
    for stem, (name, animations, held) in tool_variants.items():
        xml_file(VARIANTS / f"{stem}.xml", variant(name, animations, held))

    # Fighting: the axe and the adze use vanilla's one-handed axe swings; the knife its own.
    swings = [
        animation("biped/infantry/axe/attack_melee_shield_01.dae", "attack_melee", 180, 0.5, "attack1"),
        animation("biped/infantry/axe/attack_melee_shieldarm_01.dae", "attack_melee", 160, 0.5, "attack2"),
        animation("biped/infantry/axe/attack_melee_shield_01.dae", "attack_melee", 170, 0.5, "attack3"),
        animation("biped/infantry/axe/attack_melee_shieldarm_01.dae", "attack_melee", 150, 0.5, "attack4"),
    ]
    stabs = [
        animation(f"biped/infantry/knife/attack_melee_knife_{c}.dae", "attack_melee", 100, 0.5, f"attack{i + 1}")
        for i, c in enumerate("abc")
    ]
    xml_file(VARIANTS / "attack_melee_axe.xml", variant("attack_melee", swings, {"weapon_R": axe}))
    xml_file(VARIANTS / "attack_melee_adze.xml", variant("attack_melee", swings, {"weapon_R": adze}))
    xml_file(VARIANTS / "attack_melee_knife.xml", variant("attack_melee", stabs, {"weapon_R": knife}))

    # Carrying: vanilla's carrying animations; resources are the ones of Woikos (food, wood, timber,
    # stone, clay) plus meat, which UnitAI names after the specific type.
    carries = {  # name: (animation stem, shuttle prop, attach point)
        "food": ("grain", "props/units/shuttle_basket_back.xml", "back"),
        "wood": ("wood", "props/units/shuttle_wood.xml", "weapon_R"),
        "timber": ("wood", "props/units/shuttle_wood.xml", "weapon_R"),
        "stone": ("ore", "props/units/shuttle_stone.xml", "weapon_R"),
        "clay": ("ore", "props/units/shuttle_stone.xml", "weapon_R"),
    }
    for sex, letter in (("male", "m"), ("female", "f")):
        for name, (stem, shuttle, point) in carries.items():
            animations = [
                animation(f"biped/gatherer/idle_carry_{stem}_{letter}.dae", "Idle", 20),
                animation(f"biped/gatherer/carry_{stem}_{letter}.dae", "Walk", 20),
                animation(f"biped/gatherer/carry_{stem}_{letter}.dae", "Run", 20),
            ]
            xml_file(VARIANTS / f"carry_{name}_{sex}.xml", variant(f"carry_{name}", animations, {point: shuttle}))
    # Meat: two shuttles for men, one for women (as vanilla does).
    for sex, letter, shuttles in (
        (
            "male",
            "m",
            {"weapon_R": "props/units/shuttle_meat_male_R.xml", "weapon_L": "props/units/shuttle_meat_male_L.xml"},
        ),
        ("female", "f", {"weapon_R": "props/units/shuttle_meat_female.xml"}),
    ):
        animations = [
            animation(f"biped/gatherer/idle_carry_meat_{letter}.dae", "Idle", 20),
            animation(f"biped/gatherer/carry_meat_{letter}.dae", "Walk", 20),
            animation(f"biped/gatherer/carry_meat_{letter}.dae", "Run", 20),
        ]
        xml_file(VARIANTS / f"carry_meat_{sex}.xml", variant("carry_meat", animations, shuttles))


# --------------------------------------------------------------------------- heads

HAIR = [
    ("hair-black", 2, "52 42 30"),
    ("hair-dark brown", 4, "75 61 38"),
    ("hair-brown", 3, "99 82 53"),
    ("hair-medium brown", 1, "138 110 61"),
]
MALE_FACES = ["celt_a", "celt_b", "celt_c", "celt_d", "celt_g", "celt_j"]
FEMALE_FACES = [("Face-01", "celt_fem_b"), ("Face-02", "celt_fem_boudicca_1"), ("Face-03", "celt_fem_c")]


NORMAL_SPEC = (
    "      <textures>\n"
    '        <texture file="default_norm.png" name="normTex"/>\n'
    '        <texture file="null_black.dds" name="specTex"/>\n'
    "      </textures>\n"
)


def texture_variant(name: str, texture: str, frequency: int = 1) -> str:
    """A variant that only sets the base texture."""
    return (
        f'    <variant frequency="{frequency}" name="{name}">\n'
        "      <textures>\n"
        f'        <texture file="{texture}" name="baseTex"/>\n'
        "      </textures>\n"
        "    </variant>\n"
    )


def skin_group(stem: str) -> str:
    """The three skins `skeletal/woikos/<stem>_0N.png` as one group of variants."""
    rows = "".join(texture_variant(f"{stem}_0{n}", f"skeletal/woikos/{stem}_0{n}.png") for n in (1, 2, 3))
    return f"  <group>\n{rows}  </group>\n"


def person_actor(mesh: str, body_props: list[str], skins: str, movement: list[str], actions: list[str]) -> str:
    """An actor of a person: body (mesh, head and held props), skins, movement variants, action variants."""
    props_xml = "\n        ".join(body_props)
    return (
        '<actor version="1">\n  <castshadow/>\n'
        f"  <group>\n    <variant>\n      <mesh>{mesh}</mesh>\n      <props>\n        {props_xml}\n      </props>\n"
        f"{NORMAL_SPEC}    </variant>\n  </group>\n"
        f"{skin_group(skins)}"
        "  <group>\n" + "\n".join(movement) + "\n  </group>\n"
        "  <group>\n" + "\n".join(actions) + "\n  </group>\n"
        "  <material>player_trans_norm_spec.xml</material>\n</actor>\n"
    )


def hair_group() -> str:
    rows = "".join(
        f'    <variant frequency="{freq}" name="{name}">\n      <color>{rgb}</color>\n    </variant>\n'
        for name, freq, rgb in HAIR
    )
    return f"  <group>\n{rows}  </group>\n"


def head_actor(meshes: list[tuple[str, str]], faces: list[tuple[str, str]]) -> str:
    """A head: hair mesh variants x face textures x hair colours. Vanilla's heads and faces; dark Neolithic hair."""
    mesh_rows = "".join(
        f'    <variant frequency="1" name="{n}">\n      <mesh>{m}</mesh>\n    </variant>\n' for n, m in meshes
    )
    face_rows = "".join(texture_variant(n, f"props/head/{t}.dds") for n, t in faces)
    return (
        '<actor version="1">\n  <castshadow/>\n'
        f"  <group>\n{mesh_rows}  </group>\n  <group>\n{face_rows}  </group>\n{hair_group()}"
        f"  <group>\n    <variant>\n{NORMAL_SPEC}    </variant>\n  </group>\n"
        "  <material>objectcolor_norm_spec.xml</material>\n</actor>\n"
    )


def write_heads() -> None:
    male_faces = [(f"face-{c[-1]}", c) for c in MALE_FACES]
    heads = ART / "actors/props/units/heads/woikos"
    xml_file(heads / "farmer_male.xml", head_actor([("hair-long", "props/new/head_longhair.dae")], male_faces))
    xml_file(
        heads / "forager_male.xml",
        head_actor(
            [("beard", "props/new/head_beard_small.dae"), ("hair-long", "props/new/head_longhair.dae")], male_faces
        ),
    )
    xml_file(
        heads / "female.xml",
        head_actor(
            [
                ("Hair-Bun", "props/new/dudette_head_a.dae"),
                ("Hair-Long", "props/new/head_boudicca.dae"),
                ("Hair-Short", "props/new/head_female_d.dae"),
            ],
            FEMALE_FACES,
        ),
    )


# --------------------------------------------------------------------------- units


class Look:
    """What differs between the two peoples and the two sexes: body mesh, head, skins."""

    def __init__(self, mesh: str, head: str, skins: str):
        self.mesh, self.head, self.skins = mesh, head, skins  # skins: stem of skeletal/woikos/<stem>_NN.png


LOOKS = {
    ("farmer", "male"): Look("skeletal/new/m_tunic_short.dae", "farmer_male", "lbk_tunic"),
    ("farmer", "female"): Look("skeletal/new/f_dress.dae", "female", "lbk_dress"),
    ("forager", "male"): Look("skeletal/new/m_tunic_short.dae", "forager_male", "forager_m"),
    ("forager", "female"): Look("skeletal/new/f_naked.dae", "female", "forager_f"),
}

# What a person holds at rest, and the fighting variant.
ROLES = {
    "unarmed": {"held": {}, "melee": "attack_melee_knife", "ranged": False},
    "axe": {"held": {"weapon_R": TOOL.format("axe")}, "melee": "attack_melee_axe", "ranged": False},
    "adze": {"held": {"weapon_R": TOOL.format("adze")}, "melee": "attack_melee_adze", "ranged": False},
    "bow": {
        "held": {
            "weapon_bow": TOOL.format("bow"),
            "back": TOOL.format("quiver_back"),
            "weapon_R": "props/units/weapons/arrow_back.xml",
        },
        "melee": "attack_melee_knife",
        "ranged": True,
    },
}

SEXES = {
    "male": {
        "movement": "biped/base_peasant_male.xml",
        "archer_movement": "biped/base_archer_relax.xml",
        "fruit": "biped/gather_fruit.xml",
        "build": "biped/build.xml",
        "build_farm": "biped/build_farm.xml",
    },
    "female": {
        "movement": "biped/female_base_walk.xml",
        "archer_movement": "biped/base_archer_relax_fem.xml",
        "fruit": "biped/female_gather_fruit.xml",
        "build": "biped/female_build.xml",
        "build_farm": "biped/female_build_farm.xml",
    },
}

CARRIES = ("food", "wood", "timber", "stone", "clay", "meat")
APPROACHES = ("tree", "grain", "rock", "pit", "meat")
VANILLA_APPROACHES = ("fruit", "praise")


def unit_actor(people: str, sex: str, role: str, mesh: str | None = None) -> str:
    look, spec, sx = LOOKS[(people, sex)], ROLES[role], SEXES[sex]
    held: dict[str, str] = dict(spec["held"])
    body_props = [prop("head", HEAD.format(look.head))] + [prop(point, actor) for point, actor in held.items()]
    movement = [f'    <variant file="{sx["archer_movement"] if spec["ranged"] else sx["movement"]}"/>']
    movement += [f'    <variant file="woikos/biped/carry_{c}_{sex}.xml"/>' for c in CARRIES]
    movement += [f'    <variant file="woikos/biped/approach_{a}.xml"/>' for a in APPROACHES]
    movement += [f'    <variant file="biped/approach_{a}.xml"/>' for a in VANILLA_APPROACHES]
    actions = [
        '    <variant frequency="1" name="Idle"/>',
        '    <variant file="biped/attack_capture.xml"/>',
        f'    <variant file="woikos/biped/{spec["melee"]}.xml"/>',
    ]
    if spec["ranged"]:
        actions.append('    <variant file="biped/attack_ranged_archer.xml"/>')
    actions += ['    <variant file="woikos/biped/attack_slaughter.xml"/>']
    actions += [f'    <variant file="woikos/biped/gather_{g}.xml"/>' for g in ("tree", "grain", "rock", "pit", "meat")]
    actions += [f'    <variant file="{sx["fruit"]}"/>', '    <variant file="biped/gather_praise.xml"/>']
    actions += [
        f'    <variant file="{sx["build"]}"/>',
        f'    <variant file="{sx["build_farm"]}"/>',
        '    <variant file="biped/death_infantry.xml"/>',
    ]
    return person_actor(mesh or look.mesh, body_props, look.skins, movement, actions)


def write_units() -> None:
    root = ACTORS / "units/woikos"
    for sex in SEXES:
        for role in ROLES:
            xml_file(root / f"lbk/{role}_{sex}.xml", unit_actor("farmer", sex, role))
        # Hunter-gatherers: a bow, always.
        xml_file(root / f"forager_{sex}.xml", unit_actor("forager", sex, "bow"))


# --------------------------------------------------------------------------- children


def write_children() -> None:
    """Children: the adult skeleton scaled by tools/build_child.py (mesh, animations and heads), in the farmers'
    clothes. They wander and play dead; they gather and fight nothing, so they only have the idle, walk,
    run and death variants."""
    heads = ART / "actors/props/units/heads/woikos"
    male_faces = [(f"face-{c[-1]}", c) for c in MALE_FACES]
    xml_file(heads / "child_male.xml", head_actor([("hair-long", "props/woikos/child_head_longhair.dae")], male_faces))
    xml_file(
        heads / "child_female.xml",
        head_actor(
            [
                ("Hair-Bun", "props/woikos/child_head_dudette_head_a.dae"),
                ("Hair-Long", "props/woikos/child_head_boudicca.dae"),
                ("Hair-Short", "props/woikos/child_head_female_d.dae"),
            ],
            FEMALE_FACES,
        ),
    )
    for sex, letter in (("male", "m"), ("female", "f")):
        idle = animation(f"woikos/child/idle_relax_{letter}.dae", "Idle", 100)
        walk = animation(f"woikos/child/walk_relax_{letter}.dae", "Walk", 25 if letter == "m" else 22)
        run = [animation("woikos/child/run.dae", "Run", 5 + i, id=f"run{i + 1}") for i in range(3)]
        body = "\n    ".join([idle, walk, *run])
        xml_file(
            VARIANTS / f"child_movement_{sex}.xml",
            f'<variant name="Base" frequency="1">\n  <animations>\n    {body}\n  </animations>\n</variant>\n',
        )
        mesh = "skeletal/woikos/child_m_tunic_short.dae" if sex == "male" else "skeletal/woikos/child_f_dress.dae"
        look = LOOKS[("farmer", sex)]
        xml_file(
            ACTORS / f"units/woikos/lbk/child_{sex}.xml",
            person_actor(
                mesh,
                [prop("head", HEAD.format("child_" + sex))],
                look.skins,
                [f'    <variant file="woikos/biped/child_movement_{sex}.xml"/>'],
                ['    <variant frequency="1" name="Idle"/>', '    <variant file="woikos/biped/child_death.xml"/>'],
            ),
        )
    deaths = [animation(f"woikos/child/death_{c}.dae", "Death", 60, id=f"death{i + 1}") for i, c in enumerate("ab")]
    body = "\n    ".join(deaths)
    xml_file(
        VARIANTS / "child_death.xml",
        f'<variant file="biped/base_death_infantry.xml">\n  <animations>\n    {body}\n  </animations>\n</variant>\n',
    )


def main() -> None:
    write_variants()
    write_heads()
    write_units()
    write_children()


if __name__ == "__main__":
    main()
