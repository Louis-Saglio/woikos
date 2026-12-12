/**
 * Woikos layer over 0 A.D.'s ResourceGatherer: gathering trains the
 * gatherer's skill and wears the village's tools, and a field's fertility
 * scales its yield. Loaded after ResourceGatherer.js (files load in name order).
 */
{
	const basePerformGather = ResourceGatherer.prototype.PerformGather;
	const baseGetTargetGatherRate = ResourceGatherer.prototype.GetTargetGatherRate;

	ResourceGatherer.prototype.PerformGather = function(data, lateness)
	{
		const target = this.target;
		const cmpSupply = Engine.QueryInterface(target, IID_ResourceSupply);
		const type = cmpSupply && cmpSupply.GetType();
		const rate = type ? this.GetTargetGatherRate(target) : 0;
		const before = type ? this.carrying[type.generic] || 0 : 0;

		basePerformGather.call(this, data, lateness);

		if (!rate)
			return;
		const gathered = (this.carrying[type.generic] || 0) - before;
		if (gathered <= 0)
			return;
		const activity = WoikosData("skills").ResourceActivity[type.generic + "." + type.specific];
		if (activity)
			Engine.QueryInterface(this.entity, IID_WoikosPerson)?.RecordWork(activity, gathered / rate);
		Engine.QueryInterface(target, IID_WoikosField)?.RecordHarvest(gathered);
	};

	ResourceGatherer.prototype.GetTargetGatherRate = function(target)
	{
		const rate = baseGetTargetGatherRate.call(this, target);
		const cmpField = Engine.QueryInterface(target, IID_WoikosField);
		return cmpField ? rate * cmpField.GetYieldFactor() : rate;
	};

	Engine.ReRegisterComponentType(IID_ResourceGatherer, "ResourceGatherer", ResourceGatherer);
}
