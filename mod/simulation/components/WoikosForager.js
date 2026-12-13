/**
 * A member of a hunter-gatherer band: tells its band when a village's people
 * attack it, so that the band's attitude towards that village sours.
 */
function WoikosForager() {}

WoikosForager.prototype.Schema =
	"<a:help>A hunter-gatherer (member of a WoikosBand).</a:help>" +
	"<empty/>";

WoikosForager.prototype.OnAttacked = function(msg)
{
	const attacker = msg.attackerOwner ?? Engine.QueryInterface(msg.attacker, IID_Ownership)?.GetOwner();
	if (!(attacker > 0))
		return;
	for (const band of Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem).GetBands())
	{
		const cmpBand = Engine.QueryInterface(band, IID_WoikosBand);
		if (cmpBand.GetMembers().indexOf(this.entity) != -1)
			cmpBand.ReportAttack(attacker);
	}
};

Engine.RegisterComponentType(IID_WoikosForager, "WoikosForager", WoikosForager);
