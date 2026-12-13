Engine.LoadLibrary("rmgen");
Engine.LoadLibrary("rmgen-common");
Engine.LoadLibrary("rmbiome");

/**
 * Loess valley: a river winds through a wooded loess plateau. Its floodplain
 * is wet meadow (floods keep trees from taking: aurochs and the best
 * pasture); the terraces above are closed oak and lime forest with hazel on
 * the edges and a few natural clearings (deer, boar, wolves). Each player
 * starts in a clearing on the terrace edge, within reach of the river, so
 * that the floodplain between them is the land they end up competing for.
 *
 * The forest and the wildlife are placed close to the equilibrium of the
 * ecosystem (simulation/data/woikos/ecosystem.json), so that the living
 * world does not lurch in its first decades. Counts scale with the map's
 * area, so densities do not depend on the map size.
 */
export function* generateMap()
{
	setBiome("generic/temperate");
	const ecosystem = Engine.ReadJSONFile("simulation/data/woikos/ecosystem.json");

	const heightRiverbed = -2.5;
	const heightFord = -0.5;
	const heightFloodplain = 1.3;
	const heightPlateau = 9;

	globalThis.g_Map = new RandomMap(heightFloodplain, "temperate_grass_04");
	const size = g_Map.getSize();
	const centre = g_Map.getCenter();
	const tileArea = 16;
	const km2 = size * size * tileArea / 1e6;
	const numPlayers = getNumPlayers();

	const clRiver = g_Map.createTileClass();
	const clFloodplain = g_Map.createTileClass();
	const clForest = g_Map.createTileClass();
	const clClearing = g_Map.createTileClass();
	const clPlayer = g_Map.createTileClass();
	const clResource = g_Map.createTileClass();
	const clAnimal = g_Map.createTileClass();

	// The river, west to east, with fords.
	paintRiver({
		"parallel": false,
		"start": new Vector2D(0, centre.y),
		"end": new Vector2D(size, centre.y),
		"width": fractionToTiles(0.03),
		"fadeDist": 3,
		"deviation": 0.5,
		"heightRiverbed": heightRiverbed,
		"heightLand": heightFloodplain,
		"meanderShort": 12,
		"meanderLong": 20,
		"waterFunc": (position, height, fraction) => {
			clRiver.add(position);
			const ford = [0.15, 0.4, 0.62, 0.85].some(at => Math.abs(fraction - at) < 0.02);
			if (ford && height < heightFord)
				g_Map.setHeight(position, heightFord);
			createTerrain("temperate_mud_01").place(position);
		}
	});
	yield 10;

	// Shape the valley from the distance to the river: floodplain, terrace slope, plateau.
	const distance = distanceToClass(clRiver, size);
	const floodplainWidth = fractionToTiles(0.07);
	const slopeWidth = 12;
	const relief = new Noise2D(4);
	const detail = new Noise2D(19);
	for (let x = 0; x < size; ++x)
		for (let z = 0; z < size; ++z)
		{
			const d = distance[x][z];
			if (d < 3)
				continue;
			const position = new Vector2D(x, z);
			const noise = relief.get(x / size, z / size) - 0.5;
			const t = Math.max(0, Math.min(1, (d - floodplainWidth - 6 * noise) / slopeWidth));
			const rise = t * t * (3 - 2 * t);
			const floodplain = heightFloodplain + 1.6 * (detail.get(x / size, z / size) - 0.5) * 2;
			const plateau = heightPlateau + 6 * noise;
			g_Map.setHeight(position, floodplain + (plateau - floodplain) * rise);
			if (rise < 0.5)
				clFloodplain.add(position);
		}
	yield 20;

	// Players on both banks, at the terrace edge, spread along the river.
	const playerIDs = sortAllPlayers();
	const playerPositions = [];
	const terraceEdge = floodplainWidth + slopeWidth - 2;
	const sides = [playerIDs.filter((_, i) => i % 2 == 0), playerIDs.filter((_, i) => i % 2 == 1)];
	for (let side = 0; side < 2; ++side)
		sides[side].forEach((playerID, i) => {
			const x = Math.round(size * (i + 1) / (sides[side].length + 1) + randFloat(-0.04, 0.04) * size);
			const step = side ? -1 : 1;
			let z = Math.round(centre.y);
			while (z > 0 && z < size - 1 && distance[x][z] < terraceEdge)
				z += step;
			playerPositions[playerID] = new Vector2D(x, z);
		});
	for (const playerID of playerIDs)
		createArea(new ClumpPlacer(diskArea(12), 0.8, 0.3, Infinity, playerPositions[playerID]),
			[new TileClassPainter(clPlayer), new TileClassPainter(clClearing)]);

	// Hunter-gatherer camps: small clearings deep in the plateau forest, far from the founders.
	const bandCamps = [];
	const clBand = g_Map.createTileClass();
	for (let i = 0; i < Math.max(1, Math.round(km2 / 3)); ++i)
		for (let attempt = 0; attempt < 200; ++attempt)
		{
			const point = new Vector2D(randIntExclusive(20, size - 20), randIntExclusive(20, size - 20));
			if (distance[point.x][point.y] < floodplainWidth + slopeWidth + 10 ||
				playerIDs.some(playerID => playerPositions[playerID].distanceTo(point) < 75) ||
				bandCamps.some(camp => camp.distanceTo(point) < 100))
				continue;
			bandCamps.push(point);
			createArea(new ClumpPlacer(diskArea(4), 0.9, 0.5, Infinity, point), [new TileClassPainter(clBand), new TileClassPainter(clClearing)]);
			break;
		}

	// A few natural clearings on the plateau (windthrow, beaver meadows).
	createAreas(new ClumpPlacer(diskArea(9), 0.6, 0.2, Infinity),
		new TileClassPainter(clClearing),
		avoidClasses(clFloodplain, 4, clPlayer, 30, clClearing, 25),
		Math.round(4 * km2));
	yield 30;

	// Vegetation at about the ecosystem's equilibrium: closed forest on the
	// terraces, groves on the higher spots of the floodplain, hazel on edges.
	const plants = ecosystem.Plants;
	const stageShares = species => {
		const stages = plants[species].Stages;
		const total = Object.values(stages).reduce((sum, stage) => sum + stage.MeanYears, 0);
		return Object.keys(stages).map(name => [name, stages[name].MeanYears / total]);
	};
	const shares = { "oak": stageShares("oak"), "lime": stageShares("lime"), "hazel": stageShares("hazel") };
	const pickStage = species => {
		let draw = randFloat(0, 1);
		for (const [name, share] of shares[species])
			if ((draw -= share) <= 0)
				return name;
		return "mature";
	};
	const template = species => plants[species].Stages[pickStage(species)].Template;
	const floodHeight = ecosystem.Flooding.Height;

	for (let x = 1; x < size - 1; ++x)
		for (let z = 1; z < size - 1; ++z)
		{
			const position = new Vector2D(x, z);
			if (clRiver.has(position) || clPlayer.has(position))
				continue;
			const height = g_Map.getHeight(position);
			const lowGround = height < floodHeight;
			const clearing = clClearing.has(position);
			const edge = clClearing.countMembersInRadius(position, 3) > 0 || clPlayer.countMembersInRadius(position, 5) > 0;
			let chance;
			if (lowGround)
				chance = 0.002;
			else if (clearing)
				chance = 0.01;
			else if (clFloodplain.has(position))
				chance = 0.08;
			else
				chance = 0.17;
			if (!lowGround && !clearing)
			{
				clForest.add(position);
				createTerrain(clFloodplain.has(position) ? "temperate_forestfloor_02" : "temperate_forestfloor_01").place(position);
			}
			if (!randBool(chance))
				continue;
			const species = edge || clearing ? (randBool(0.6) ? "hazel" : "oak") : (randBool(0.55) ? "oak" : "lime");
			g_Map.placeEntityPassable(template(species), 0, randomPositionOnTile(position), randomAngle());
		}
	yield 55;

	// Each household of founders starts near flint, clay, hazel and a few large oaks
	// (distances in tiles of 4 m).
	const placeNear = (entity, owner, origin, minRadius, maxRadius, count = 1, spread = 2) => {
		for (let attempt = 0; attempt < 40; ++attempt)
		{
			const point = Vector2D.add(origin, new Vector2D(randFloat(minRadius, maxRadius), 0).rotate(randomAngle()));
			if (!g_Map.inMapBounds(point) || !g_Map.validTilePassable(point) || g_Map.getHeight(point.clone().round()) < floodHeight ||
				clResource.countMembersInRadius(point, 4))
				continue;
			for (let i = 0; i < count; ++i)
				g_Map.placeEntityPassable(entity, owner, Vector2D.add(point, new Vector2D(randFloat(0, spread), 0).rotate(randomAngle())), randomAngle());
			clResource.add(point.clone().round());
			return point;
		}
		return undefined;
	};

	for (const playerID of playerIDs)
	{
		const home = playerPositions[playerID];
		placeStartingEntities(home, playerID, getStartingEntities(playerID), 5);
		placeNear("gaia/woikos/flint", 0, home, 20, 28);
		placeNear("gaia/woikos/clay_pit", 0, home, 14, 20);
		for (let i = 0; i < 3; ++i)
			placeNear("gaia/woikos/hazel", 0, home, 10, 15);
		placeNear("gaia/woikos/oak_mature", 0, home, 12, 16, 5, 4);
	}
	yield 65;

	for (const camp of bandCamps)
		g_Map.placeEntityPassable("gaia/woikos/forager_camp", 0, camp, randomAngle());

	// Springs on the plateau; flint on the plateau; clay on the floodplain.
	const awayFromPlayers = avoidClasses(clPlayer, 20, clRiver, 2, clResource, 12, clBand, 6);
	const placeScattered = (entity, count, constraints) =>
		createObjectGroups(new SimpleGroup([new SimpleObject(entity, 1, 1, 0, 0)], false, clResource),
			0, constraints, count, 100);
	placeScattered("gaia/woikos/spring", Math.round(3 * km2), [awayFromPlayers, avoidClasses(clFloodplain, 6)]);
	placeScattered("gaia/woikos/flint", Math.round(1.5 * km2), [awayFromPlayers, avoidClasses(clFloodplain, 2)]);
	placeScattered("gaia/woikos/clay_pit", Math.round(2 * km2), [awayFromPlayers, stayClasses(clFloodplain, 0)]);
	yield 75;

	// Wildlife: herds by habitat, at about half of what the land can carry.
	const animals = ecosystem.Animals;
	const placeHerds = (species, constraints) => {
		const data = animals[species];
		const herdSize = (data.Herd.Min + data.Herd.Max) / 2;
		const herds = Math.max(1, Math.round(0.5 * data.Density * km2 / herdSize));
		for (let i = 0; i < herds; ++i)
			createObjectGroups(
				new SimpleGroup([new SimpleObject(pickRandom(data.Templates), data.Herd.Min, data.Herd.Max, 1, 4)], false, clAnimal),
				0, constraints, 1, 100);
	};
	const wild = avoidClasses(clPlayer, 40, clRiver, 2, clAnimal, 15);
	placeHerds("red_deer", [wild]);
	placeHerds("boar", [wild, stayClasses(clForest, 1)]);
	placeHerds("aurochs", [wild, stayClasses(clFloodplain, 1)]);
	placeHerds("wolf", [avoidClasses(clPlayer, 70, clRiver, 2, clAnimal, 25), stayClasses(clForest, 1)]);
	placeHerds("bear", [avoidClasses(clPlayer, 70, clRiver, 2, clAnimal, 25), stayClasses(clForest, 2)]);
	yield 90;

	createDecoration(
		[[new SimpleObject("actor|props/flora/grass_soft_large_tall.xml", 1, 3, 0, 1)],
			[new SimpleObject("actor|props/flora/grass_soft_large.xml", 2, 4, 0, 1.5)],
			[new SimpleObject("actor|props/flora/cattails.xml", 1, 3, 0, 1)]],
		[scaleByMapArea(60), scaleByMapArea(40), scaleByMapArea(20)],
		avoidClasses(clForest, 0, clPlayer, 6, clRiver, 1, clResource, 2));

	return g_Map;
}

/**
 * Distance in tiles from every tile to the nearest tile of a class
 * (breadth-first, 8-connected).
 * @return {number[][]} - distance[x][z].
 */
function distanceToClass(tileClass, size)
{
	const distance = [];
	const queue = [];
	for (let x = 0; x < size; ++x)
	{
		distance.push(new Array(size).fill(Infinity));
		for (let z = 0; z < size; ++z)
			if (tileClass.has(new Vector2D(x, z)))
			{
				distance[x][z] = 0;
				queue.push(x, z);
			}
	}
	for (let head = 0; head < queue.length; head += 2)
	{
		const x = queue[head];
		const z = queue[head + 1];
		const next = distance[x][z] + 1;
		for (let dx = -1; dx <= 1; ++dx)
			for (let dz = -1; dz <= 1; ++dz)
			{
				const nx = x + dx;
				const nz = z + dz;
				if (nx < 0 || nz < 0 || nx >= size || nz >= size || distance[nx][nz] <= next)
					continue;
				distance[nx][nz] = next;
				queue.push(nx, nz);
			}
	}
	return distance;
}
