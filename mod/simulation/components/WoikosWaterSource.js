/**
 * A spring, stream or well where people draw water. Springs dry up in dry
 * climate phases; permanent sources (wells, large rivers) never do.
 */
function WoikosWaterSource() {}

WoikosWaterSource.prototype.Schema =
	"<a:help>A source of drinking water for houses nearby.</a:help>" +
	"<a:example><Permanent>false</Permanent></a:example>" +
	"<element name='Permanent'><data type='boolean'/></element>";

WoikosWaterSource.prototype.IsFlowing = function()
{
	if (this.template.Permanent == "true")
		return true;
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosClimate)?.SpringsFlow() ?? true;
};

Engine.RegisterComponentType(IID_WoikosWaterSource, "WoikosWaterSource", WoikosWaterSource);
