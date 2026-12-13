/**
 * Woikos's victory condition: hold the target population (WoikosVictory).
 * A village whose people are all dead is defeated.
 */
{
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	cmpTrigger.ConquestAddVictoryCondition({
		"classFilter": "Person",
		"defeatReason": markForTranslation("%(player)s has been defeated (all their people are dead).")
	});
	Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosVictory).Enable();
}
