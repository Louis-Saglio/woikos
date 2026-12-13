/**
 * Woikos harness: when the harness settings ask for a tour, selects one
 * entity of each kind in turn and centres the camera on it, a few seconds
 * each, so that screenshots show every selection panel.
 */
var g_WoikosHarnessTour = {
	"stops": [
		{ "owner": 1, "className": "Person" },
		{ "owner": 1, "className": "Longhouse" },
		{ "owner": 1, "className": "Camp" },
		{ "owner": 1, "className": "Field" },
		{ "owner": 1, "className": "Domestic" },
		{ "owner": 0, "className": "ForagerCamp" },
		{ "owner": 0, "className": "Plant" },
		{ "owner": 0, "className": "Animal" }
	],
	"settings": undefined,
	"next": 0,
	"lastStop": 0,

	"onTick": function()
	{
		if (this.settings === undefined)
			this.settings = Engine.ReadJSONFile("simulation/data/woikos_harness.json") || {};
		if (!this.settings.tour)
			return;
		const now = Date.now();
		if (now - this.lastStop < this.settings.tour * 1000)
			return;
		this.lastStop = now;
		for (let tries = 0; tries < this.stops.length; ++tries)
		{
			const stop = this.stops[this.next];
			this.next = (this.next + 1) % this.stops.length;
			const found = Engine.GuiInterfaceCall("WoikosHarnessFind", stop);
			if (!found.length)
				continue;
			const entity = found[Math.floor(found.length / 2)];
			const state = GetEntityState(entity);
			if (!state || !state.position)
				continue;
			g_Selection.reset();
			g_Selection.addList([entity], true, true);
			Engine.CameraMoveTo(state.position.x, state.position.z);
			print("[TOUR] " + stop.className + " " + entity + "\n");
			return;
		}
	}
};
