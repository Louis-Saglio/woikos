/**
 * Ends the benchmark game after the number of in-game minutes set in
 * woikos_bench_params.json, so that the engine exits by itself.
 */
Trigger.prototype.WoikosBenchEnd = function()
{
	Engine.QueryInterface(SYSTEM_ENTITY, IID_EndGameManager).MarkPlayersAsWon([1], () => "Benchmark over.", () => "");
};

{
	const params = Engine.ReadJSONFile("simulation/data/woikos_bench_params.json");
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	cmpTrigger.DoAfterDelay(params.minutes * 60 * 1000, "WoikosBenchEnd", {});
}
