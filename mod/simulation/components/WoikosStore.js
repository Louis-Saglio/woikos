/**
 * Food storage: the village keeps this much food from spoiling.
 */
function WoikosStore() {}

WoikosStore.prototype.Schema =
	"<a:help>Food the building keeps from spoiling.</a:help>" +
	"<a:example><Capacity>600</Capacity></a:example>" +
	"<element name='Capacity'><data type='nonNegativeInteger'/></element>";

WoikosStore.prototype.GetCapacity = function()
{
	return +this.template.Capacity;
};

Engine.RegisterComponentType(IID_WoikosStore, "WoikosStore", WoikosStore);
