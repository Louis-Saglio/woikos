/**
 * An animal of the living landscape, wild (owned by gaia) or livestock
 * (owned by a player). The ecosystem settles it once a year (births, deaths,
 * dispersal) and keeps it with its herd.
 */
function WoikosAnimal() {}

WoikosAnimal.prototype.Schema =
	"<a:help>An animal of Woikos's ecosystem. Rates per species: simulation/data/woikos/ecosystem.json.</a:help>" +
	"<a:example><Species>red_deer</Species></a:example>" +
	"<element name='Species' a:help='Key in ecosystem.json Animals.'><text/></element>";

WoikosAnimal.prototype.Init = function()
{
	this.herd = 0;
	Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem)?.AddAnimal(this.entity);
};

WoikosAnimal.prototype.OnDestroy = function()
{
	Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem)?.RemoveAnimal(this.entity);
};

WoikosAnimal.prototype.GetSpecies = function()
{
	return this.template.Species;
};

WoikosAnimal.prototype.GetSpeciesData = function()
{
	return WoikosData("ecosystem").Animals[this.template.Species];
};

WoikosAnimal.prototype.GetHerd = function()
{
	return this.herd;
};

WoikosAnimal.prototype.SetHerd = function(herd)
{
	this.herd = herd;
};

Engine.RegisterComponentType(IID_WoikosAnimal, "WoikosAnimal", WoikosAnimal);
