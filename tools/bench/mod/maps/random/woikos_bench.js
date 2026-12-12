Engine.LoadLibrary("rmgen");

/**
 * Benchmark map: flat grass, trees in clumps, animals scattered uniformly.
 * Every count comes from woikos_bench_params.json, written by tools/bench/run.py.
 */
export function* generateMap()
{
	const params = Engine.ReadJSONFile("simulation/data/woikos_bench_params.json");

	globalThis.g_Map = new RandomMap(3, "temperate_grass_04");
	const size = g_Map.getSize();
	const margin = 8;
	const randomTile = () => new Vector2D(randFloat(margin, size - margin), randFloat(margin, size - margin));

	const clumpSize = 40;
	for (let placed = 0; placed < params.trees;)
	{
		const centre = randomTile();
		for (let i = 0; i < clumpSize && placed < params.trees; ++i, ++placed)
		{
			const offset = new Vector2D(randFloat(-8, 8), randFloat(-8, 8));
			g_Map.placeEntityPassable(params.treeTemplate, 0, Vector2D.add(centre, offset), randomAngle());
		}
	}
	yield 50;

	for (let i = 0; i < params.animals; ++i)
		g_Map.placeEntityPassable(params.animalTemplate, 0, randomTile(), randomAngle());

	return g_Map;
}
