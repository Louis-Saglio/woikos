/**
 * A tree or shrub of the living landscape. Its species and life stage are
 * template values; the ecosystem settles it once a year (growth, seeding,
 * browsing, death) and a stage change replaces the entity with the template
 * of the next stage.
 */
function WoikosPlant() {}

WoikosPlant.prototype.Schema =
	"<a:help>A plant of Woikos's ecosystem. Rates per species and stage: simulation/data/woikos/ecosystem.json.</a:help>" +
	"<a:example><Species>oak</Species><Stage>mature</Stage></a:example>" +
	"<element name='Species' a:help='Key in ecosystem.json Plants.'><text/></element>" +
	"<element name='Stage' a:help='Key in the species Stages.'><text/></element>";

WoikosPlant.prototype.Init = function()
{
	Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem)?.AddPlant(this.entity);
};

WoikosPlant.prototype.OnDestroy = function()
{
	Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem)?.RemovePlant(this.entity);
};

WoikosPlant.prototype.GetSpecies = function()
{
	return this.template.Species;
};

WoikosPlant.prototype.GetStage = function()
{
	return this.template.Stage;
};

/**
 * @return {Object} - This stage's data from ecosystem.json.
 */
WoikosPlant.prototype.GetStageData = function()
{
	return WoikosData("ecosystem").Plants[this.template.Species].Stages[this.template.Stage];
};

Engine.RegisterComponentType(IID_WoikosPlant, "WoikosPlant", WoikosPlant);
