/**
 * Woikos harness: lets the harness's GUI tour find entities by class, to
 * show each kind of selection on screen (tools/run.py --visual --tour).
 */
{
	GuiInterface.prototype.WoikosHarnessFind = function(player, args)
	{
		const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
		return cmpRangeManager.GetEntitiesByPlayer(args.owner).filter(entity =>
			Engine.QueryInterface(entity, IID_Identity)?.HasClass(args.className) &&
			Engine.QueryInterface(entity, IID_Position)?.IsInWorld());
	};

	GuiInterface.prototype.exposedFunctions = Object.assign({}, GuiInterface.prototype.exposedFunctions, {
		"WoikosHarnessFind": 1
	});

	Engine.ReRegisterComponentType(IID_GuiInterface, "GuiInterface", GuiInterface);
}
