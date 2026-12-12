/**
 * Woikos layer over 0 A.D.'s Builder: building trains the builder's skill
 * and wears the village's tools.
 */
{
	const basePerformBuilding = Builder.prototype.PerformBuilding;

	Builder.prototype.PerformBuilding = function(data, lateness)
	{
		const target = this.target;
		basePerformBuilding.call(this, data, lateness);
		if (target == this.target)
			Engine.QueryInterface(this.entity, IID_WoikosPerson)?.RecordWork("build", this.BUILD_INTERVAL / 1000);
	};

	Engine.ReRegisterComponentType(IID_Builder, "Builder", Builder);
}
