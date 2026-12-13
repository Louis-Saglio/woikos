/**
 * Walks the camera through the shots listed in woikos_art_preview.json and
 * prints one "[ARTPREVIEW] shot <name>" line when a shot is steady, which
 * tells preview.py to take its screenshot. The game then exits after the
 * last shot.
 *
 * A shot is {"name", "x", "z", "yaw", "pitch", "zoom", "height"}: the camera
 * pivots around the ground point (x, z) raised by `height` metres, `zoom`
 * metres away, looking down `pitch` degrees; `yaw` is in degrees.
 *
 * A shot may carry `orders`, given when the shot starts, to show units at work:
 * {"unit": tag, "type": "gather|attack|repair|walk", "target": tag | undefined,
 *  "x": .., "z": ..}, where tags are the `tag` fields of the scene's items
 * (entity ids follow the items' order, from 150), and `settle` (ms) replacing
 * the default wait before the screenshot.
 */
var g_WoikosArtPreview = {
	"params": undefined,
	"start": undefined,
	"shot": -1,
	"shotStart": 0,
	"reported": false,
	"ordered": -1,
	"ids": undefined,
	"warmupMs": 4000,
	"settleMs": 2500,
	"holdMs": 1500,

	"tick": function()
	{
		const now = Date.now();
		if (this.start === undefined)
		{
			this.params = Engine.ReadJSONFile("simulation/data/woikos_art_preview.json");
			this.holdMs = this.params.holdMs ?? this.holdMs;
			this.start = now;
			Engine.CameraMoveTo(this.params.items[0].x, this.params.items[0].z);
			return;
		}
		if (now - this.start < this.warmupMs)
			return;
		if (this.shot < 0)
		{
			if (g_ShowGUI && !this.params.showGui)
				toggleGUI();
			this.shot = 0;
			this.shotStart = now;
		}

		const shots = this.params.shots;
		const shot = shots[this.shot];
		if (this.ordered != this.shot)
		{
			this.ordered = this.shot;
			this.giveOrders(shot);
		}
		this.apply(shot);
		if (!this.reported && now - this.shotStart > (shot.settle ?? this.settleMs))
		{
			print("[ARTPREVIEW] shot " + shot.name + "\n");
			this.reported = true;
		}
		if (this.reported && now - this.shotStart > this.settleMs + this.holdMs)
		{
			++this.shot;
			this.reported = false;
			this.shotStart = now;
			if (this.shot >= shots.length)
			{
				print("[ARTPREVIEW] done\n");
				Engine.Exit(0);
			}
		}
	},

	/** Entity ids of the items, by tag: the map script places them in order from id 150. */
	"idOf": function(tag)
	{
		if (!this.ids)
		{
			this.ids = {};
			this.params.items.forEach((item, i) => {
				if (item.tag)
					this.ids[item.tag] = 150 + i;
			});
		}
		return this.ids[tag];
	},

	"giveOrders": function(shot)
	{
		for (const order of shot.orders || [])
		{
			const cmd = { "type": order.type, "entities": [this.idOf(order.unit)], "queued": false };
			if (order.type == "walk")
			{
				cmd.x = order.x;
				cmd.z = order.z;
			}
			else
			{
				cmd.target = this.idOf(order.target);
				if (order.type == "attack")
					cmd.allowCapture = false;
			}
			Engine.PostNetworkCommand(cmd);
			print("[ARTPREVIEW] order " + JSON.stringify(cmd) + "\n");
		}
	},

	"yawSign": 1,

	/**
	 * SetCameraData takes the camera *position*, not its pivot: put the camera
	 * `zoom` metres from the target, along the viewing direction. The sign of
	 * the yaw is checked once against the engine's own idea of the pivot.
	 */
	"apply": function(shot)
	{
		const pitch = shot.pitch * Math.PI / 180;
		const yaw = shot.yaw * Math.PI / 180;
		const y = shot.height ?? 0;
		const place = sign => {
			const forward = [sign * Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
			Engine.SetCameraData(shot.x - forward[0] * shot.zoom, y - forward[1] * shot.zoom, shot.z - forward[2] * shot.zoom,
				pitch, yaw, shot.zoom);
		};
		place(this.yawSign);
		const pivot = Engine.GetCameraPivot();
		if (Math.hypot(pivot.x - shot.x, pivot.z - shot.z) > 1)
		{
			this.yawSign = -this.yawSign;
			place(this.yawSign);
		}
	}
};
