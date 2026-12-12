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
	return settings;
};
