Engine.LoadLibrary("rmgen");

/**
 * Art preview map: flat grass and the entities listed in
 * simulation/data/woikos_art_preview.json, written by tools/art-preview/preview.py:
 *
 *   {"items": [{"template": "actor|structures/woikos/longhouse.xml",
 *               "x": 256, "z": 256, "angle": 0, "player": 1}, ...]}
 *
 * Positions are in metres (the map functions want tiles: converted here).
 * `angle` is the entity's rotation about the vertical axis in radians, as in
 * simulation templates (rmgen measures orientations from the X axis instead).
 * Templates starting with "actor|" show a bare actor, without any gameplay.
 * Items are placed in order, so their entity ids run from 150 (the director relies on it).
 */
export function* generateMap()
{
	const params = Engine.ReadJSONFile("simulation/data/woikos_art_preview.json");

	globalThis.g_Map = new RandomMap(0, params.terrain || "temperate_grass_04");

	for (const item of params.items)
		g_Map.placeEntityAnywhere(item.template, item.player ?? 1, new Vector2D(item.x, item.z).div(TERRAIN_TILE_SIZE),
			Math.PI / 2 - (item.angle ?? 0));

	yield 50;

	return g_Map;
}
