/**
 * Shared helpers of Woikos's simulation code.
 *
 * Tunable values live in simulation/data/woikos/*.json, never in the code:
 * WoikosData() reads them once and caches them (they are constant during a
 * game, so the cache is not part of the simulation state).
 */

const g_WoikosDataCache = {};

/**
 * @param {string} name - File name in simulation/data/woikos/, without extension.
 * @return {Object} - The parsed, frozen file.
 */
function WoikosData(name)
{
	if (!g_WoikosDataCache[name])
	{
		const data = Engine.ReadJSONFile("simulation/data/woikos/" + name + ".json");
		if (!data)
			throw new Error("Woikos: missing data file simulation/data/woikos/" + name + ".json");
		g_WoikosDataCache[name] = deepfreeze(data);
	}
	return g_WoikosDataCache[name];
}

/**
 * Piecewise-linear function given by points [[x0, y0], [x1, y1], ...] sorted by x,
 * constant beyond its ends.
 */
function WoikosInterpolate(points, x)
{
	if (x <= points[0][0])
		return points[0][1];
	for (let i = 1; i < points.length; ++i)
		if (x <= points[i][0])
		{
			const [x0, y0] = points[i - 1];
			const [x1, y1] = points[i];
			return y0 + (y1 - y0) * (x - x0) / (x1 - x0);
		}
	return points[points.length - 1][1];
}

/**
 * Number of events of a yearly expected count: the integer part, plus one
 * more with the probability of the fractional part.
 */
function WoikosRandomCount(expected)
{
	const whole = Math.floor(expected);
	return whole + (randBool(expected - whole) ? 1 : 0);
}

/**
 * @return {Vector2D|undefined} - The 2D position of an entity in the world.
 */
function WoikosPosition(entity)
{
	const cmpPosition = Engine.QueryInterface(entity, IID_Position);
	return cmpPosition && cmpPosition.IsInWorld() ? cmpPosition.GetPosition2D() : undefined;
}

/**
 * Entities implementing an interface within a range of a point, nearest first.
 * @param {number[]} owners - Player IDs to match; gaia is 0.
 */
function WoikosEntitiesAround(position, range, owners, iid)
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).ExecuteQueryAroundPos(position, 0, range, owners, iid, false);
}

/**
 * A random point at a distance in [minRange, maxRange] of a centre, inside the
 * map with a margin; undefined when the draw falls outside.
 */
function WoikosRandomPointAround(centre, minRange, maxRange, margin = 12)
{
	const angle = randFloat(0, 2 * Math.PI);
	const distance = randFloat(minRange, maxRange);
	const point = new Vector2D(centre.x + distance * Math.cos(angle), centre.y + distance * Math.sin(angle));
	const size = WoikosMapSize();
	if (point.x < margin || point.y < margin || point.x > size - margin || point.y > size - margin)
		return undefined;
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	if (cmpRangeManager.GetLosCircular())
	{
		const radius = size / 2;
		if (Math.euclidDistance2D(point.x, point.y, radius, radius) > radius - margin)
			return undefined;
	}
	return point;
}

/**
 * Height of the ground above the water surface at a point (negative under water).
 */
function WoikosHeightAboveWater(point)
{
	const ground = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain).GetGroundLevel(point.x, point.y);
	const water = Engine.QueryInterface(SYSTEM_ENTITY, IID_WaterManager)?.GetWaterLevel(point.x, point.y) ?? -Infinity;
	return ground - water;
}

function WoikosMapSize()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain).GetMapSize();
}

function WoikosMapCentre()
{
	const size = WoikosMapSize();
	return new Vector2D(size / 2, size / 2);
}

function WoikosMapAreaKm2()
{
	const size = WoikosMapSize() / 1000;
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).GetLosCircular() ? Math.PI * size * size / 4 : size * size;
}

/**
 * A random dry point near the edge of the map, or undefined.
 */
function WoikosRandomEdgePoint(margin)
{
	const centre = WoikosMapCentre();
	for (let attempt = 0; attempt < 10; ++attempt)
	{
		const angle = randFloat(0, 2 * Math.PI);
		const direction = new Vector2D(Math.cos(angle), Math.sin(angle));
		// Distance to the edge along that direction: the circle, or the square.
		const reach = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).GetLosCircular() ?
			centre.x : centre.x / Math.max(Math.abs(direction.x), Math.abs(direction.y));
		const point = Vector2D.add(centre, direction.mult(reach - margin));
		if (WoikosHeightAboveWater(point) >= 0)
			return point;
	}
	return undefined;
}

/**
 * Creates an entity at a point with a random orientation.
 * @return {number} - The entity, or INVALID_ENTITY.
 */
function WoikosSpawn(template, position, owner)
{
	const entity = Engine.AddEntity(template);
	if (entity == INVALID_ENTITY)
		return entity;
	const cmpPosition = Engine.QueryInterface(entity, IID_Position);
	cmpPosition.JumpTo(position.x, position.y);
	cmpPosition.SetYRotation(randFloat(-Math.PI, Math.PI));
	Engine.QueryInterface(entity, IID_Ownership)?.SetOwner(owner);
	return entity;
}

/**
 * Whether a newly spawned static entity stands on free, passable ground;
 * destroys it otherwise.
 */
function WoikosKeepIfPlaceable(entity)
{
	const cmpObstruction = Engine.QueryInterface(entity, IID_Obstruction);
	if (!cmpObstruction || cmpObstruction.CheckFoundation("default", false) == "success")
		return true;
	Engine.DestroyEntity(entity);
	return false;
}

/**
 * Shows a message to the given players in the chat area.
 */
function WoikosNotify(players, message, parameters = {})
{
	Engine.QueryInterface(SYSTEM_ENTITY, IID_GuiInterface).PushNotification({
		"type": "text",
		"players": players,
		"message": message,
		"parameters": parameters
	});
}

/**
 * Whether an entity attacks another one on sight: a hunter-gatherer and a
 * village's person only when the band is hostile to that village.
 */
function WoikosFightsOnSight(entity, target)
{
	let cmpForager = Engine.QueryInterface(entity, IID_WoikosForager);
	let other = target;
	if (!cmpForager)
	{
		cmpForager = Engine.QueryInterface(target, IID_WoikosForager);
		other = entity;
	}
	if (!cmpForager)
		return true;
	const owner = Engine.QueryInterface(other, IID_Ownership)?.GetOwner();
	return !(owner > 0) || cmpForager.IsHostileTo(owner);
}

Engine.RegisterGlobal("WoikosData", WoikosData);
Engine.RegisterGlobal("WoikosInterpolate", WoikosInterpolate);
Engine.RegisterGlobal("WoikosRandomCount", WoikosRandomCount);
Engine.RegisterGlobal("WoikosPosition", WoikosPosition);
Engine.RegisterGlobal("WoikosEntitiesAround", WoikosEntitiesAround);
Engine.RegisterGlobal("WoikosRandomPointAround", WoikosRandomPointAround);
Engine.RegisterGlobal("WoikosSpawn", WoikosSpawn);
Engine.RegisterGlobal("WoikosHeightAboveWater", WoikosHeightAboveWater);
Engine.RegisterGlobal("WoikosMapSize", WoikosMapSize);
Engine.RegisterGlobal("WoikosMapCentre", WoikosMapCentre);
Engine.RegisterGlobal("WoikosMapAreaKm2", WoikosMapAreaKm2);
Engine.RegisterGlobal("WoikosRandomEdgePoint", WoikosRandomEdgePoint);
Engine.RegisterGlobal("WoikosKeepIfPlaceable", WoikosKeepIfPlaceable);
Engine.RegisterGlobal("WoikosNotify", WoikosNotify);
Engine.RegisterGlobal("WoikosFightsOnSight", WoikosFightsOnSight);
