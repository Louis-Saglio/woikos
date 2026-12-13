/**
 * A member of a hunter-gatherer band: tells its band when a village's people
 * attack it, so that the band's attitude towards that village sours.
 */
function WoikosForager() {}

WoikosForager.prototype.Schema =
	"<a:help>A hunter-gatherer (member of a WoikosBand).</a:help>" +
	"<empty/>";

/**
 * @return {Object|undefined} - The WoikosBand component of this person's band.
 */
WoikosForager.prototype.GetBand = function()
{
	for (const band of Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem).GetBands())
	{
		const cmpBand = Engine.QueryInterface(band, IID_WoikosBand);
		if (cmpBand.GetMembers().indexOf(this.entity) != -1)
			return cmpBand;
	}
	return undefined;
};

/**
 * Whether this person's band is hostile to a village.
 */
WoikosForager.prototype.IsHostileTo = function(player)
{
	return this.GetBand()?.GetMood(player) == "hostile";
};

WoikosForager.prototype.OnAttacked = function(msg)
{
	const attacker = msg.attackerOwner ?? Engine.QueryInterface(msg.attacker, IID_Ownership)?.GetOwner();
	if (attacker > 0)
		this.GetBand()?.ReportAttack(attacker);
};

Engine.RegisterComponentType(IID_WoikosForager, "WoikosForager", WoikosForager);
