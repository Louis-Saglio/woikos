/**
 * Woikos layer over 0 A.D.'s Attack: hunting animals and shooting arrows
 * train the hunting skill (a good hunter is a good archer) and wear the
 * village's tools (arrowheads are lost and broken).
 */
{
	const basePerformAttack = Attack.prototype.PerformAttack;

	Attack.prototype.PerformAttack = function(type, target)
	{
		basePerformAttack.call(this, type, target);
		if (type != "Ranged" && !Engine.QueryInterface(target, IID_WoikosAnimal))
			return;
		Engine.QueryInterface(this.entity, IID_WoikosPerson)?.RecordWork("hunt", this.GetRepeatTime(type) / 1000);
	};

	Engine.ReRegisterComponentType(IID_Attack, "Attack", Attack);
}
