/**
 * Woikos layer over 0 A.D.'s GuiInterface: entity states carry what the GUI
 * shows about people, houses, fields and plants, and the GUI can ask for the
 * village, the climate and the ecosystem.
 */
{
	const baseGetEntityState = GuiInterface.prototype.GetEntityState;

	GuiInterface.prototype.GetEntityState = function(player, ent)
	{
		const ret = baseGetEntityState.call(this, player, ent);
		if (!ret)
			return ret;
		const woikos = {};
		for (const [key, iid] of [["person", IID_WoikosPerson], ["house", IID_WoikosHouse], ["field", IID_WoikosField]])
		{
			const cmp = Engine.QueryInterface(ent, iid);
			if (cmp)
				woikos[key] = cmp.GetState();
		}
		const cmpBand = Engine.QueryInterface(ent, IID_WoikosBand);
		if (cmpBand)
			woikos.band = cmpBand.GetState(player);
		const cmpPlant = Engine.QueryInterface(ent, IID_WoikosPlant);
		if (cmpPlant)
			woikos.plant = { "species": cmpPlant.GetSpecies(), "stage": cmpPlant.GetStage() };
		if (Object.keys(woikos).length)
			ret.woikos = woikos;
		return ret;
	};

	/**
	 * @param {number} args - Player whose village to describe (default: the caller).
	 */
	GuiInterface.prototype.WoikosGetVillageState = function(player, args)
	{
		const cmpVillage = QueryPlayerIDInterface(args ?? player, IID_WoikosVillage);
		return cmpVillage ? cmpVillage.GetState() : undefined;
	};

	GuiInterface.prototype.WoikosGetVillageHistory = function(player, args)
	{
		const cmpVillage = QueryPlayerIDInterface(args ?? player, IID_WoikosVillage);
		return cmpVillage ? cmpVillage.GetHistory() : [];
	};

	GuiInterface.prototype.WoikosGetClimate = function(player)
	{
		return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosClimate)?.GetState();
	};

	GuiInterface.prototype.WoikosGetCensus = function(player)
	{
		return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem)?.GetCensus();
	};

	GuiInterface.prototype.WoikosGetVictory = function(player)
	{
		return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosVictory)?.GetState();
	};

	GuiInterface.prototype.exposedFunctions = Object.assign({}, GuiInterface.prototype.exposedFunctions, {
		"WoikosGetVillageState": 1,
		"WoikosGetVillageHistory": 1,
		"WoikosGetClimate": 1,
		"WoikosGetCensus": 1,
		"WoikosGetVictory": 1
	});

	Engine.ReRegisterComponentType(IID_GuiInterface, "GuiInterface", GuiInterface);
}
