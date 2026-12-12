Engine.LoadLibrary("rmgen");
Engine.LoadLibrary("rmgen-common");
Engine.LoadLibrary("rmbiome");

/**
 * Loess valley: a river crosses a wooded loess plateau. Its floodplain is
 * open land (aurochs, the best soils); oak and lime forests with hazel on
 * their edges cover the plateau (deer, boar, wolves). Players start on both
 * sides of the river, each near a spring, a flint outcrop and a clay bed,
 * so that the land between them is what they end up competing for.
 *
 * Every count is scaled by the map's area in km², so the density of the
 * living world does not depend on the map size.
 */
export function* generateMap()
{
	setBiome("generic/temperate");

	const heightLand = 3;
	const heightRiverbed = -3;
	const heightFord = -0.6;

	globalThis.g_Map = new RandomMap(heightLand, "temperate_grass_04");
	const size = g_Map.getSize();
	const centre = g_Map.getCenter();
	const km2 = Math.square(size * 4 / 1000);
	const numPlayers = getNumPlayers();

	const clRiver = g_Map.createTileClass();
	const clFloodplain = g_Map.createTileClass();
	const clForest = g_Map.createTileClass();
	const clPlayer = g_Map.createTileClass();
	const clResource = g_Map.createTileClass();
	const clAnimal = g_Map.createTileClass();

	// The river, west to east, with fords.
	paintRiver({
		"parallel": false,
		"start": new Vector2D(0, centre.y),
		"end": new Vector2D(size, centre.y),
		"width": fractionToTiles(0.035),
		"fadeDist": 4,
		"deviation": 0.6,
		"heightRiverbed": heightRiverbed,
		"heightLand": heightLand,
		"meanderShort": 14,
		"meanderLong": 22,
		"waterFunc": (position, height, fraction) => {
			clRiver.add(position);
			const ford = [0.2, 0.45, 0.7, 0.9].some(at => Math.abs(fraction - at) < 0.025);
			if (ford && height < heightFord)
				g_Map.setHeight(position, heightFord);
			createTerrain("temperate_mud_01").place(position);
		}
	});
	yield 15;

	createBumps(avoidClasses(clRiver, 4), scaleByMapSize(60, 240), 2, 7, 3, 0, 3);

	// Floodplain and banks.
	for (let x = 0; x < size; ++x)
		for (let z = 0; z < size; ++z)
		{
			const position = new Vector2D(x, z);
			if (clRiver.has(position))
				continue;
			const nearRiver = clRiver.countMembersInRadius(position, 14);
			if (!nearRiver)
				continue;
			clFloodplain.add(position);
			if (clRiver.countMembersInRadius(position, 2))
				createTerrain("temperate_grass_mud_01").place(position);
		}
	yield 25;

	// Players on both banks, spread along the river.
	const playerIDs = sortAllPlayers();
	const playerPositions = [];
	const sides = [playerIDs.filter((_, i) => i % 2 == 0), playerIDs.filter((_, i) => i % 2 == 1)];
	for (let side = 0; side < 2; ++side)
		sides[side].forEach((playerID, i) => {
			const x = size * (i + 1) / (sides[side].length + 1) + randFloat(-0.05, 0.05) * size;
			const z = centre.y + (side ? -1 : 1) * fractionToTiles(0.31);
			playerPositions[playerID] = new Vector2D(x, z).round();
		});
	for (const playerID of playerIDs)
		createArea(new ClumpPlacer(diskArea(18), 0.9, 0.5, Infinity, playerPositions[playerID]), new TileClassPainter(clPlayer));
	yield 35;

	// Forests: two octaves of noise over the plateau, thinner on the floodplain.
	const coarse = new Noise2D(5);
	const fine = new Noise2D(17);
	const forestThreshold = 0.5;
	const pickSpecies = edge => {
		if (edge && randBool(0.3))
			return "hazel";
		return randBool(0.55) ? "oak" : "lime";
	};
	const pickStage = species => {
		if (species == "hazel")
			return randBool(0.15) ? "sapling" : "mature";
		const draw = randFloat(0, 1);
		return draw < 0.62 ? "mature" : draw < 0.86 ? "young" : draw < 0.94 ? "sapling" : "dead";
	};
	const plantTemplate = (species, stage) =>
		species == "hazel" ? (stage == "sapling" ? "gaia/woikos/hazel_sapling" : "gaia/woikos/hazel") : "gaia/woikos/" + species + "_" + stage;

	for (let x = 1; x < size - 1; ++x)
		for (let z = 1; z < size - 1; ++z)
		{
			const position = new Vector2D(x, z);
			if (clRiver.has(position) || clPlayer.countMembersInRadius(position, 6))
				continue;
			let density = 0.7 * coarse.get(x / size, z / size) + 0.3 * fine.get(x / size, z / size);
			if (clFloodplain.has(position))
				density -= 0.15;
			if (density < forestThreshold)
			{
				if (randBool(0.003))
					g_Map.placeEntityPassable(plantTemplate("oak", "mature"), 0, randomPositionOnTile(position), randomAngle());
				continue;
			}
			clForest.add(position);
			createTerrain(density > 0.58 ? "temperate_forestfloor_01" : "temperate_forestfloor_02").place(position);
			const edge = density < 0.55;
			if (!randBool(edge ? 0.12 : 0.2))
				continue;
			const species = pickSpecies(edge);
			g_Map.placeEntityPassable(plantTemplate(species, pickStage(species)), 0, randomPositionOnTile(position), randomAngle());
		}
	yield 55;

	// Each household of founders starts near water, flint, clay, hazel and a few oaks.
	const placeNear = (template, owner, origin, minRadius, maxRadius, count = 1, spread = 2) => {
		for (let attempt = 0; attempt < 30; ++attempt)
		{
			const point = Vector2D.add(origin, new Vector2D(randFloat(minRadius, maxRadius), 0).rotate(randomAngle()));
			if (!g_Map.validTilePassable(point) || clRiver.countMembersInRadius(point, 3) || clResource.countMembersInRadius(point, 4))
				continue;
			for (let i = 0; i < count; ++i)
				g_Map.placeEntityPassable(template, owner, Vector2D.add(point, new Vector2D(randFloat(0, spread), 0).rotate(randomAngle())), randomAngle());
			clResource.add(point.clone().round());
			return point;
		}
		return undefined;
	};

	for (const playerID of playerIDs)
	{
		const home = playerPositions[playerID];
		placeStartingEntities(home, playerID, getStartingEntities(playerID), 5);
		placeNear("gaia/woikos/spring", 0, home, 9, 14);
		placeNear("gaia/woikos/flint", 0, home, 24, 32);
		placeNear("gaia/woikos/clay_pit", 0, home, 18, 26);
		for (let i = 0; i < 3; ++i)
			placeNear("gaia/woikos/hazel", 0, home, 12, 22);
		placeNear("gaia/woikos/oak_mature", 0, home, 16, 24, 6, 6);
		placeNear("gaia/woikos/oak_young", 0, home, 16, 26, 3, 5);
	}
	yield 65;

	// Water, stone and clay across the map: springs on the plateau, clay on the banks.
	const awayFromPlayers = avoidClasses(clPlayer, 25, clRiver, 2, clResource, 12);
	const placeScattered = (template, count, constraint) => {
		for (let i = 0; i < count; ++i)
			createObjectGroupsDeprecated(new SimpleGroup([new SimpleObject(template, 1, 1, 0, 0)], true, clResource), 0, constraint, 1, 50);
	};
	placeScattered("gaia/woikos/spring", Math.round(3 * km2), [awayFromPlayers, avoidClasses(clFloodplain, 0)]);
	placeScattered("gaia/woikos/flint", Math.round(1.5 * km2), [awayFromPlayers]);
	placeScattered("gaia/woikos/clay_pit", Math.round(2 * km2), [awayFromPlayers, stayClasses(clFloodplain, 0)]);
	yield 75;

	// Wildlife, in herds, by habitat, away from the founders.
	const placeHerds = (template, herds, minSize, maxSize, constraint) => {
		for (let i = 0; i < herds; ++i)
			createObjectGroupsDeprecated(
				new SimpleGroup([new SimpleObject(template, minSize, maxSize, 1, 5)], true, clAnimal),
				0, constraint, 1, 50);
	};
	const wild = avoidClasses(clPlayer, 35, clRiver, 2, clAnimal, 12);
	placeHerds("gaia/woikos/red_deer", Math.round(3 * km2), 3, 6, [wild]);
	placeHerds("gaia/woikos/boar", Math.round(2 * km2), 2, 4, [wild, stayClasses(clForest, 2)]);
	placeHerds("gaia/woikos/aurochs", Math.max(1, Math.round(0.8 * km2)), 3, 6, [wild, avoidClasses(clForest, 4)]);
	placeHerds("gaia/woikos/wolf", Math.max(2, Math.round(0.6 * km2)), 3, 4, [avoidClasses(clPlayer, 60, clRiver, 2, clAnimal, 20), stayClasses(clForest, 1)]);
	placeHerds("gaia/woikos/bear", Math.round(0.5 * km2), 1, 1, [avoidClasses(clPlayer, 50, clRiver, 2, clAnimal, 20), stayClasses(clForest, 3)]);
	yield 90;

	createDecoration(
		[[new SimpleObject("actor|props/flora/grass_soft_large_tall.xml", 1, 3, 0, 1)],
			[new SimpleObject("actor|props/flora/grass_soft_large.xml", 2, 4, 0, 1.5)],
			[new SimpleObject("actor|props/flora/cattails.xml", 1, 3, 0, 1)]],
		[scaleByMapArea(40), scaleByMapArea(40), scaleByMapArea(10)],
		avoidClasses(clForest, 0, clPlayer, 6, clRiver, 1, clResource, 2));

	return g_Map;
}
