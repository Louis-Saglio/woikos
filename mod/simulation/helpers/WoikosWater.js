/**
 * Whether there is open water (river, lake) within a range of a point:
 * samples the terrain on three rings around it.
 */
function WoikosHasOpenWater(position, range, samples)
{
	const cmpWater = Engine.QueryInterface(SYSTEM_ENTITY, IID_WaterManager);
	const cmpTerrain = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain);
	if (!cmpWater || !cmpTerrain)
		return false;
	const size = cmpTerrain.GetMapSize();
	for (const fraction of [1 / 3, 2 / 3, 1])
		for (let i = 0; i < samples; ++i)
		{
			const angle = 2 * Math.PI * i / samples;
			const x = position.x + range * fraction * Math.cos(angle);
			const z = position.y + range * fraction * Math.sin(angle);
			if (x < 0 || z < 0 || x >= size || z >= size)
				continue;
			if (cmpWater.GetWaterLevel(x, z) > cmpTerrain.GetGroundLevel(x, z) + 0.3)
				return true;
		}
	return false;
}

Engine.RegisterGlobal("WoikosHasOpenWater", WoikosHasOpenWater);
