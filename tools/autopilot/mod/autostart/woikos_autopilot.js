/**
 * Woikos autopilot: adds the autopilot trigger script to every autostarted
 * game. The engine loads every file of autostart/ in name order, so this
 * wraps whatever parseCmdLineArgs is at that point.
 */
const woikosAutopilotBaseParseCmdLineArgs = parseCmdLineArgs;

parseCmdLineArgs = function(settings, cmdLineArgs)
{
	woikosAutopilotBaseParseCmdLineArgs(settings, cmdLineArgs);
	settings.triggerScripts.customScripts.add("scripts/woikos_autopilot.js");
	return settings;
};
