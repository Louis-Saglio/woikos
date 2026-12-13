/**
 * Woikos harness: adds the harness trigger script to every autostarted game.
 * The engine loads every file of autostart/ in name order, so this wraps the
 * public parseCmdLineArgs.
 */
const woikosHarnessBaseParseCmdLineArgs = parseCmdLineArgs;

parseCmdLineArgs = function(settings, cmdLineArgs)
{
	woikosHarnessBaseParseCmdLineArgs(settings, cmdLineArgs);
	settings.triggerScripts.customScripts.add("scripts/woikos_harness.js");
	// Without a victory condition the game is endless (a lone player would
	// otherwise win at once as the last player standing).
	if (!Engine.ReadJSONFile("simulation/data/woikos_harness.json").victory)
		settings.victoryConditions.setEnabled("woikos_population", false);
	return settings;
};
