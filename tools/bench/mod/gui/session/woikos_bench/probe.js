/**
 * Samples the smoothed frame rate once a second after a warm-up, prints one
 * "[BENCH] fps" line per sample, then quits. The camera looks at the centre
 * of the map from the default height, as a player would.
 */
var g_WoikosBench = {
	"warmupMs": 8000,
	"sampleMs": 30000,
	"start": undefined,
	"lastSample": 0,

	"tick": function()
	{
		const now = Date.now();
		if (this.start === undefined)
		{
			this.start = now;
			const size = g_InitAttributes.settings.Size * 4;
			Engine.CameraMoveTo(size / 2, size / 2);
			return;
		}
		const elapsed = now - this.start;
		if (elapsed < this.warmupMs || now - this.lastSample < 1000)
			return;
		this.lastSample = now;
		print("[BENCH] fps " + Engine.GetFPS() + "\n");
		if (elapsed > this.warmupMs + this.sampleMs)
			Engine.Exit(0);
	}
};
