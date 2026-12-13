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
		villages.push(state);
	}
	const climate = Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosClimate).GetState();
	const report = {
		"year": cmpCalendar.GetYear(),
		"calendarTicks": cmpCalendar.ticks,
		"climate": climate ? climate.name : undefined,
		"census": Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem).GetCensus(),
		"villages": villages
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
	cmpTrigger.DoAfterDelay(500, "WoikosHarnessReport", {});
	cmpTrigger.DoRepeatedly(settings.reportEvery * yearLength, "WoikosHarnessReport", {}, settings.reportEvery * yearLength);
	cmpTrigger.DoAfterDelay(settings.years * yearLength, "WoikosHarnessEnd", {});
}
