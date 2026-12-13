/**
 * Woikos layer over 0 A.D.'s EndGameManager: "last player alive" only ends
 * games that began with rivals. A village alone on its map (or allied
 * villages only) plays for the population goal, not for being the last one
 * standing, which 0 A.D. would grant at once.
 */
{
	const baseAlliedVictoryCheck = EndGameManager.prototype.AlliedVictoryCheck;

	EndGameManager.prototype.AlliedVictoryCheck = function()
	{
		if (this.skipAlliedVictoryCheck || this.endlessGame)
			return;
		if (this.woikosRivals === undefined)
			this.woikosRivals = this.WoikosHasRivals();
		if (this.woikosRivals)
			baseAlliedVictoryCheck.call(this);
	};

	/**
	 * Whether two players are not mutual allies.
	 */
	EndGameManager.prototype.WoikosHasRivals = function()
	{
		const numPlayers = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager).GetNumPlayers();
		for (let player = 1; player < numPlayers; ++player)
			for (let other = player + 1; other < numPlayers; ++other)
				if (!QueryPlayerIDInterface(player, IID_Diplomacy).IsMutualAlly(other))
					return true;
		return false;
	};

	Engine.ReRegisterComponentType(IID_EndGameManager, "EndGameManager", EndGameManager);
}
