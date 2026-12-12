/**
 * A permanent garden field. Its fertility falls with every harvest and rises
 * with the manure of livestock kept nearby; yields follow fertility and the
 * climate. A field nobody harvests for some years is abandoned and the land
 * returns to the forest.
 */
function WoikosField() {}

WoikosField.prototype.Schema =
	"<a:help>Fertility of a field.</a:help>" +
	"<a:example><MinFertility>0.35</MinFertility><Depletion>0.0008</Depletion><Manure>0.02</Manure><ManureRange>40</ManureRange><MaxManure>0.12</MaxManure><AbandonYears>6</AbandonYears></a:example>" +
	"<element name='MinFertility' a:help='Fertility never falls below this (fallow-like floor of loess soil).'><ref name='nonNegativeDecimal'/></element>" +
	"<element name='Depletion' a:help='Fertility lost per unit of food harvested.'><ref name='nonNegativeDecimal'/></element>" +
	"<element name='Manure' a:help='Fertility gained per year per head of livestock within ManureRange.'><ref name='nonNegativeDecimal'/></element>" +
	"<element name='ManureRange'><ref name='positiveDecimal'/></element>" +
	"<element name='MaxManure' a:help='Most fertility manure can add in a year.'><ref name='nonNegativeDecimal'/></element>" +
	"<element name='AbandonYears' a:help='Years without harvest after which the field is abandoned.'><data type='positiveInteger'/></element>";

WoikosField.prototype.Init = function()
{
	this.fertility = 1;
	this.harvested = 0;
	this.idleYears = 0;
};

/**
 * Multiplier of the gather rate of this field.
 */
WoikosField.prototype.GetYieldFactor = function()
{
	return this.fertility * (Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosClimate)?.GetFactor("Harvest") ?? 1);
};

WoikosField.prototype.RecordHarvest = function(amount)
{
	this.harvested += amount;
	this.fertility = Math.max(+this.template.MinFertility, this.fertility - amount * +this.template.Depletion);
};

/**
 * Yearly: manure from livestock nearby, abandonment.
 */
WoikosField.prototype.Settle = function()
{
	const position = WoikosPosition(this.entity);
	if (position)
	{
		const owner = Engine.QueryInterface(this.entity, IID_Ownership).GetOwner();
		let livestock = 0;
		for (const animal of WoikosEntitiesAround(position, +this.template.ManureRange, [owner], IID_WoikosAnimal))
			if (Engine.QueryInterface(animal, IID_WoikosAnimal).GetSpeciesData().Domestic)
				++livestock;
		this.fertility = Math.min(1, this.fertility + Math.min(+this.template.MaxManure, livestock * +this.template.Manure));
	}

	this.idleYears = this.harvested > 0 ? 0 : this.idleYears + 1;
	this.harvested = 0;
	if (this.idleYears >= +this.template.AbandonYears)
	{
		const owner = Engine.QueryInterface(this.entity, IID_Ownership).GetOwner();
		WoikosNotify([owner], "An untended field has been abandoned to the wild.");
		Engine.DestroyEntity(this.entity);
	}
};

WoikosField.prototype.GetState = function()
{
	return { "fertility": this.fertility, "yield": this.GetYieldFactor(), "idleYears": this.idleYears };
};

Engine.RegisterComponentType(IID_WoikosField, "WoikosField", WoikosField);
