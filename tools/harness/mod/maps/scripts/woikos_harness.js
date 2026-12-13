/**
 * Woikos harness: every few game years, prints the state of the world as one
 * "[WOIKOS] {json}" line on stdout; ends the game after the set number of
 * years. Settings: simulation/data/woikos_harness.json (written by tools/run.py).
 */
Trigger.prototype.WoikosHarnessReport = function()
{
	const cmpCalendar = Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar);
	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	const villages = [];
	for (let player = 1; player < cmpPlayerManager.GetNumPlayers(); ++player)
	{
		const cmpVillage = QueryPlayerIDInterface(player, IID_WoikosVillage);
		if (!cmpVillage)
			continue;
		const state = cmpVillage.GetState();
		state.player = player;
		state.resources = QueryPlayerIDInterface(player).GetResourceCounts();
		state.outcome = QueryPlayerIDInterface(player).GetState();
		villages.push(state);
	}
	const climate = Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosClimate).GetState();
	const report = {
		"year": cmpCalendar.GetYear(),
		"climate": climate ? climate.name : undefined,
		"census": Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem).GetCensus(),
		"villages": villages,
		// Engine load: entities with a position (map entities, mirages
		// included) and fog-of-war mirages alone.
		"engine": {
			"entities": Engine.GetEntitiesWithInterface(IID_Position).length,
			"mirages": Engine.GetEntitiesWithInterface(IID_Mirage).length,
			// Entries of 0 A.D.'s modified-value cache (see WoikosPatchModifiersManager).
			"modifierCache": Array.from(Engine.QueryInterface(SYSTEM_ENTITY, IID_ModifiersManager).cachedValues.values())
				.reduce((sum, cache) => sum + cache.size, 0)
		}
	};
	print("[WOIKOS] " + JSON.stringify(report) + "\n");
};

/**
 * Removes every player's entities: the ecosystem then runs alone, which is
 * how a map's carrying capacity is measured.
 */
Trigger.prototype.WoikosHarnessRemoveVillages = function()
{
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	for (let player = 1; player < cmpPlayerManager.GetNumPlayers(); ++player)
		for (const entity of cmpRangeManager.GetEntitiesByPlayer(player))
			Engine.DestroyEntity(entity);
};

/**
 * Test scenario "raid": a party of player 2 appears next to player 1's
 * first person and goes for player 1's people (seizing those it can).
 */
Trigger.prototype.WoikosHarnessRaid = function(data)
{
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const victims = cmpRangeManager.GetEntitiesByPlayer(1).filter(entity => Engine.QueryInterface(entity, IID_WoikosPerson));
	if (!victims.length)
		return;
	const target = WoikosPosition(victims[0]);
	const raiders = [];
	for (const role of data.roles)
	{
		const point = WoikosRandomPointAround(target, 15, 20) ?? target;
		const raider = WoikosSpawn(WoikosPersonTemplate("units/lbk/person", "male", "adult", role), point, 2);
		raiders.push(raider);
	}
	// The victims stand still, so that the test measures seizing, not running.
	for (const victim of victims)
		Engine.QueryInterface(victim, IID_UnitAI)?.SwitchToStance("standground");
	// Each raider goes for one victim: the unarmed ones to seize, the armed ones to strike.
	raiders.forEach((raider, index) => ProcessCommand(2, {
		"type": "attack",
		"entities": [raider],
		"target": victims[index % victims.length],
		"allowCapture": data.roles[index] == "unarmed",
		"queued": false
	}));
	print("[WOIKOS-RAID] " + JSON.stringify({
		"raiders": raiders,
		"victims": victims,
		"enemies": QueryPlayerIDInterface(2, IID_Diplomacy).IsEnemy(1)
	}) + "\n");
	for (const delay of [5000, 15000, 30000])
		this.DoAfterDelay(delay, "WoikosHarnessRaidReport", { "entities": raiders.concat(victims) });
};

Trigger.prototype.WoikosHarnessRaidReport = function(data)
{
	print("[WOIKOS-RAID] " + JSON.stringify(data.entities.map(entity => ({
		"entity": entity,
		"owner": Engine.QueryInterface(entity, IID_Ownership)?.GetOwner(),
		"hp": Engine.QueryInterface(entity, IID_Health)?.GetHitpoints(),
		"capture": Engine.QueryInterface(entity, IID_Capturable)?.GetCapturePoints(),
		"state": Engine.QueryInterface(entity, IID_UnitAI)?.GetCurrentState()
	}))) + "\n");
};

Trigger.prototype.WoikosHarnessEnd = function()
{
	this.WoikosHarnessReport();
	print("[WOIKOS-END]\n");
	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	const players = [];
	for (let player = 1; player < cmpPlayerManager.GetNumPlayers(); ++player)
		players.push(player);
	Engine.QueryInterface(SYSTEM_ENTITY, IID_EndGameManager).MarkPlayersAsWon(players, () => "Harness: time is up.", () => "");
};

{
	const settings = Engine.ReadJSONFile("simulation/data/woikos_harness.json");
	const yearLength = Engine.ReadJSONFile("simulation/data/woikos/calendar.json").YearLength;
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	if (settings.removeVillages)
		cmpTrigger.DoAfterDelay(100, "WoikosHarnessRemoveVillages", {});
	if (settings.scenario == "raid")
		cmpTrigger.DoAfterDelay(3000, "WoikosHarnessRaid", { "roles": ["axe", "axe", "adze", "bow", "unarmed", "unarmed"] });
	cmpTrigger.DoAfterDelay(500, "WoikosHarnessReport", {});
	cmpTrigger.DoRepeatedly(settings.reportEvery * yearLength, "WoikosHarnessReport", {}, settings.reportEvery * yearLength);
	cmpTrigger.DoAfterDelay(settings.years * yearLength, "WoikosHarnessEnd", {});
}
