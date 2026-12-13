/**
 * Woikos's player commands, added to 0 A.D.'s g_Commands (helpers/Commands.js,
 * loaded before this file).
 */

/**
 * Takes up a combat role (weapon) from the role menu.
 * cmd: { "type": "woikos-set-role", "entities": [...], "role": "bow" }
 */
g_Commands["woikos-set-role"] = function(player, cmd, data)
{
	for (const entity of data.entities)
	{
		const cmpPerson = Engine.QueryInterface(entity, IID_WoikosPerson);
		if (cmpPerson && cmpPerson.CanTakeRole(cmd.role))
			cmpPerson.Become(cmpPerson.GetStage(), cmd.role);
	}
};

/**
 * Makes a deal with a hunter-gatherer band.
 * cmd: { "type": "woikos-band-trade", "band": camp entity, "deal": index }
 */
g_Commands["woikos-band-trade"] = function(player, cmd, data)
{
	Engine.QueryInterface(cmd.band, IID_WoikosBand)?.Trade(player, cmd.deal);
};

/**
 * Asks a hunter-gatherer band for a bride.
 * cmd: { "type": "woikos-band-marry", "band": camp entity }
 */
g_Commands["woikos-band-marry"] = function(player, cmd, data)
{
	Engine.QueryInterface(cmd.band, IID_WoikosBand)?.Marry(player);
};
