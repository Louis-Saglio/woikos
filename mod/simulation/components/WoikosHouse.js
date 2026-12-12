/**
 * A dwelling: room for a household, which counts only when the house can
 * reach water. Houses age: past their lifespan they rot a little every year
 * and give no room once they are half fallen; repairing them costs timber
 * (see WoikosPatchRepairable.js).
 */
function WoikosHouse() {}

WoikosHouse.prototype.Schema =
	"<a:help>Room for people, water access and ageing of a dwelling.</a:help>" +
	"<a:example><Room>10</Room><WaterRange>160</WaterRange><Lifespan>25</Lifespan><DecayPerYear>0.08</DecayPerYear></a:example>" +
	"<element name='Room' a:help='People the house shelters.'><data type='nonNegativeInteger'/></element>" +
	"<element name='WaterRange' a:help='Metres within which the house must have water (river, flowing spring, well).'><ref name='positiveDecimal'/></element>" +
	"<element name='Lifespan' a:help='Years before the posts start to rot.'><ref name='positiveDecimal'/></element>" +
	"<element name='DecayPerYear' a:help='Share of its hitpoints a rotting house loses every year.'><ref name='nonNegativeDecimal'/></element>";

WoikosHouse.prototype.WATER_SAMPLES = 24;

WoikosHouse.prototype.Init = function()
{
	this.built = Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear();
	this.waterYear = -1;
	this.water = false;
	this.warnedRot = false;
};

WoikosHouse.prototype.GetAge = function()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear() - this.built;
};

WoikosHouse.prototype.IsRotten = function()
{
	const cmpHealth = Engine.QueryInterface(this.entity, IID_Health);
	return !!cmpHealth && cmpHealth.GetHitpoints() < cmpHealth.GetMaxHitpoints() / 2;
};

WoikosHouse.prototype.GetRoom = function()
{
	return this.IsRotten() || !this.HasWater() ? 0 : +this.template.Room;
};

/**
 * Water within reach: a flowing water source, or open water on the terrain.
 * Checked at most once a year (springs change only with the climate).
 */
WoikosHouse.prototype.HasWater = function()
{
	const year = Math.floor(Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear());
	if (year != this.waterYear)
	{
		this.waterYear = year;
		this.water = this.FindWater();
	}
	return this.water;
};

WoikosHouse.prototype.FindWater = function()
{
	const position = WoikosPosition(this.entity);
	if (!position)
		return false;
	const range = +this.template.WaterRange;
	const owners = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager).GetAllPlayers();
	for (const source of WoikosEntitiesAround(position, range, owners, IID_WoikosWaterSource))
		if (Engine.QueryInterface(source, IID_WoikosWaterSource).IsFlowing())
			return true;
	return WoikosHasOpenWater(position, range, this.WATER_SAMPLES);
};

/**
 * Yearly: past its lifespan the house rots.
 */
WoikosHouse.prototype.Settle = function()
{
	if (this.GetAge() < +this.template.Lifespan)
		return;
	const cmpHealth = Engine.QueryInterface(this.entity, IID_Health);
	if (!cmpHealth)
		return;
	cmpHealth.Reduce(cmpHealth.GetMaxHitpoints() * +this.template.DecayPerYear);
	if (this.IsRotten() && !this.warnedRot)
	{
		this.warnedRot = true;
		const owner = Engine.QueryInterface(this.entity, IID_Ownership).GetOwner();
		WoikosNotify([owner], "A longhouse's posts have rotted: it shelters nobody until it is repaired.");
	}
};

/**
 * A repair renews the posts: the house is young again.
 */
WoikosHouse.prototype.OnConstructionFinished = function(msg)
{
	if (msg.entity != this.entity)
		return;
	const cmpHealth = Engine.QueryInterface(this.entity, IID_Health);
	if (cmpHealth && cmpHealth.GetHitpoints() >= cmpHealth.GetMaxHitpoints())
	{
		this.built = Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear();
		this.warnedRot = false;
	}
};

WoikosHouse.prototype.GetState = function()
{
	return {
		"room": +this.template.Room,
		"water": this.HasWater(),
		"rotten": this.IsRotten(),
		"age": Math.floor(this.GetAge()),
		"lifespan": +this.template.Lifespan
	};
};

Engine.RegisterComponentType(IID_WoikosHouse, "WoikosHouse", WoikosHouse);
