/**
 * Walks the camera through the shots listed in woikos_art_preview.json and
 * prints one "[ARTPREVIEW] shot <name>" line when a shot is steady, which
 * tells preview.py to take its screenshot. The game then exits after the
 * last shot.
 *
 * A shot is {"name", "x", "z", "yaw", "pitch", "zoom", "height"}: the camera
 * pivots around the ground point (x, z) raised by `height` metres, `zoom`
 * metres away, looking down `pitch` degrees; `yaw` is in degrees.
 */
var g_WoikosArtPreview = {
	"params": undefined,
	"start": undefined,
	"shot": -1,
	"shotStart": 0,
	"reported": false,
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
		this.apply(shot);
		if (!this.reported && now - this.shotStart > this.settleMs)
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
