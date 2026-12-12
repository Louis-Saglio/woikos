/**
 * Woikos layer over 0 A.D.'s Repairable: repairs cost materials, a share of
 * the building's cost in proportion to the hitpoints restored (rotten posts
 * are replaced by new ones). Without the materials, the repair waits.
 */
{
	const baseRepair = Repairable.prototype.Repair;

	Repairable.prototype.Repair = function(builderEnt, rate)
	{
		const cmpHealth = Engine.QueryInterface(this.entity, IID_Health);
		const cmpCost = Engine.QueryInterface(this.entity, IID_Cost);
		const cmpPlayer = QueryOwnerInterface(this.entity);
		if (!cmpHealth || !cmpCost || !cmpPlayer)
		{
			baseRepair.call(this, builderEnt, rate);
			return;
		}
		const before = cmpHealth.GetHitpoints();
		const max = cmpHealth.GetMaxHitpoints();
		const work = Math.min(max - before, rate * this.buildMultiplier * this.GetRepairRate());
		if (work <= 0)
		{
			baseRepair.call(this, builderEnt, rate);
			return;
		}

		const share = WoikosData("buildings").RepairCostShare * work / max;
		const costs = cmpCost.GetResourceCosts();
		const stock = cmpPlayer.GetResourceCounts();
		const due = {};
		for (const type in costs)
		{
			due[type] = costs[type] * share;
			if (stock[type] < due[type])
				return;
		}
		for (const type in due)
			cmpPlayer.AddResource(type, -due[type]);
		baseRepair.call(this, builderEnt, rate);
	};

	Engine.ReRegisterComponentType(IID_Repairable, "Repairable", Repairable);
}
