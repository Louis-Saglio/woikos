/**
 * Population victory: the first player to hold the target population for a
 * number of years in a row wins. The target derives from the map's area and
 * the number of players (simulation/data/woikos/victory.json). Dormant until
 * the victory condition's trigger script enables it.
 */
function WoikosVictory() {}

WoikosVictory.prototype.Schema =
	"<a:component type='system'/><empty/>";

WoikosVictory.prototype.Init = function()
{
	this.enabled = false;
	this.target = 0;
	// Player ID -> years the target has been held in a row.
	this.held = {};
};

WoikosVictory.prototype.Enable = function()
{
	const data = WoikosData("victory");
	const players = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager).GetNonGaiaPlayers().length;
	this.target = Math.max(data.MinTarget, Math.round(data.K / Math.max(1, players) * data.PeoplePerKm2 * WoikosMapAreaKm2()));
	this.enabled = true;
};

WoikosVictory.prototype.IsEnabled = function()
{
	return this.enabled;
};

/**
 * Called by the calendar at the start of each year.
 */
WoikosVictory.prototype.NewYear = function()
{
	if (!this.enabled)
		return;
	const holdYears = WoikosData("victory").HoldYears;
	const winners = [];
	for (const player of Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager).GetActivePlayers())
	{
		const cmpVillage = QueryPlayerIDInterface(player, IID_WoikosVillage);
		if (!cmpVillage)
			continue;
		const holding = cmpVillage.GetPopulation() >= this.target;
		if (!holding)
		{
			if (this.held[player])
				WoikosNotify([player], "The village fell below the target population.");
			delete this.held[player];
			continue;
		}
		if (this.held[player] === undefined)
		{
			this.held[player] = 0;
			WoikosNotify(Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager).GetAllPlayers(),
				"%(player)s has reached the target population: they win if they hold it for %(years)s years.",
				{ "player": QueryPlayerIDInterface(player, IID_Identity)?.GetName() ?? player, "years": holdYears });
			continue;
		}
		if (++this.held[player] >= holdYears)
			winners.push(player);
	}
	if (winners.length)
		Engine.QueryInterface(SYSTEM_ENTITY, IID_EndGameManager).MarkPlayersAsWon(winners,
			n => markForPluralTranslation("%(lastPlayer)s has won (held the target population).",
				"%(players)s and %(lastPlayer)s have won (held the target population).", n),
			n => markForPluralTranslation("%(lastPlayer)s has been defeated (another village held the target population).",
				"%(players)s and %(lastPlayer)s have been defeated (another village held the target population).", n));
};

/**
 * @return {Object|undefined} - Target, years to hold and who is holding it, for the GUI.
 */
WoikosVictory.prototype.GetState = function()
{
	if (!this.enabled)
		return undefined;
	return {
		"target": this.target,
		"holdYears": WoikosData("victory").HoldYears,
		"holders": Object.keys(this.held).map(player => ({ "player": +player, "years": this.held[player] }))
	};
};

Engine.RegisterSystemComponentType(IID_WoikosVictory, "WoikosVictory", WoikosVictory);
