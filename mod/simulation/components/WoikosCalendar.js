/**
 * The game's calendar. One year lasts YearLength ms of game time; the year is
 * cut into equal slices, and every system that settles things once a year
 * (ecosystem, villages) settles in each slice the share of its entities that
 * falls in that slice, so the work is spread evenly over the year.
 *
 * Order within a tick: climate and victory (new year only), ecosystem, villages.
 */
function WoikosCalendar() {}

WoikosCalendar.prototype.Schema =
	"<a:component type='system'/><empty/>";

WoikosCalendar.prototype.Init = function()
{
	const data = WoikosData("calendar");
	this.yearLength = data.YearLength;
	this.slices = data.Slices;
	this.ticks = 0;
};

WoikosCalendar.prototype.OnGlobalInitGame = function()
{
	const cmpTimer = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer);
	const interval = this.yearLength / this.slices;
	cmpTimer.SetInterval(SYSTEM_ENTITY, IID_WoikosCalendar, "Tick", interval, interval, null);
};

/**
 * @return {number} - Game years elapsed since the start, fractional.
 */
WoikosCalendar.prototype.GetYear = function()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime() / this.yearLength;
};

WoikosCalendar.prototype.GetYearLength = function()
{
	return this.yearLength;
};

WoikosCalendar.prototype.GetSliceCount = function()
{
	return this.slices;
};

WoikosCalendar.prototype.Tick = function()
{
	const slice = this.ticks % this.slices;
	const year = Math.floor(this.ticks / this.slices);
	++this.ticks;

	if (slice == 0)
	{
		Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosClimate)?.NewYear(year);
		Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosVictory)?.NewYear(year);
	}

	Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem)?.Settle(slice, this.slices);

	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	for (const player of cmpPlayerManager.GetAllPlayers())
		QueryPlayerIDInterface(player, IID_WoikosVillage)?.Settle(slice, this.slices, year);
};

Engine.RegisterSystemComponentType(IID_WoikosCalendar, "WoikosCalendar", WoikosCalendar);
