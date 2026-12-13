/**
 * Woikos layer over 0 A.D.'s UnitAI: hunter-gatherers belong to gaia, which
 * 0 A.D. makes the enemy of every player, so villagers and hunter-gatherers
 * would fight whenever they meet. Here they only fight on sight when the band
 * is hostile to the village; orders given by a player still apply, and anyone
 * attacked still defends themselves.
 */
{
	const baseAttackEntitiesByPreference = UnitAI.prototype.AttackEntitiesByPreference;

	UnitAI.prototype.AttackEntitiesByPreference = function(entities)
	{
		return baseAttackEntitiesByPreference.call(this, entities.filter(target => WoikosFightsOnSight(this.entity, target)));
	};

	Engine.ReRegisterComponentType(IID_UnitAI, "UnitAI", UnitAI);
}
