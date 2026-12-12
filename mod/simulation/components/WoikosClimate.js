/**
 * Climate phases (mild, wet, dry, cold) lasting several years each. Other
 * systems read the current phase's factors with GetFactor().
 */
function WoikosClimate() {}

WoikosClimate.prototype.Schema =
	"<a:component type='system'/><empty/>";

WoikosClimate.prototype.Init = function()
{
	this.phase = undefined;
	this.phaseStart = 0;
	this.phaseEnd = 0;
};

/**
 * Called by the calendar at the start of each year.
 */
WoikosClimate.prototype.NewYear = function(year)
{
	if (this.phase !== undefined && year < this.phaseEnd)
		return;

	const data = WoikosData("climate");
	let years;
	if (this.phase === undefined)
	{
		this.phase = data.First.Phase;
		years = data.First.Years;
	}
	else
	{
		this.phase = this.DrawNextPhase(data.Phases);
		years = data.Phases[this.phase].Years;
		WoikosNotify(this.GetAllPlayers(), data.Phases[this.phase].Message);
	}
	this.phaseStart = year;
	this.phaseEnd = year + randIntInclusive(years[0], years[1]);
	Engine.BroadcastMessage(MT_WoikosClimateChanged, { "phase": this.phase });
};

WoikosClimate.prototype.DrawNextPhase = function(phases)
{
	const candidates = Object.keys(phases).filter(name => name != this.phase);
	let total = 0;
	for (const name of candidates)
		total += phases[name].Weight;
	let draw = randFloat(0, total);
	for (const name of candidates)
	{
		draw -= phases[name].Weight;
		if (draw <= 0)
			return name;
	}
	return candidates[candidates.length - 1];
};

WoikosClimate.prototype.GetAllPlayers = function()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager).GetAllPlayers();
};

/**
 * @param {string} factor - Growth, Breeding, Harvest or Mortality.
 */
WoikosClimate.prototype.GetFactor = function(factor)
{
	return this.phase === undefined ? 1 : WoikosData("climate").Phases[this.phase][factor];
};

WoikosClimate.prototype.SpringsFlow = function()
{
	return this.phase === undefined || WoikosData("climate").Phases[this.phase].Springs;
};

/**
 * @return {Object} - The phase for the GUI: code, name, years elapsed and left.
 */
WoikosClimate.prototype.GetState = function()
{
	if (this.phase === undefined)
		return undefined;
	const year = Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear();
	return {
		"phase": this.phase,
		"name": WoikosData("climate").Phases[this.phase].Name,
		"since": Math.floor(year - this.phaseStart),
		"left": Math.max(0, Math.ceil(this.phaseEnd - year))
	};
};

Engine.RegisterSystemComponentType(IID_WoikosClimate, "WoikosClimate", WoikosClimate);
