/**
 * Woikos layer over 0 A.D.'s ModifiersManager: forget the cached values of
 * destroyed entities.
 *
 * 0 A.D. 0.28 caches every modified value per property and per entity
 * (cachedValues) and never drops the entries of an entity that is destroyed
 * (OnGlobalOwnershipChanged returns early when the new owner is
 * INVALID_PLAYER). A vanilla game destroys few entities; Woikos destroys
 * thousands a year (saplings, trees changing stage, people growing up), so
 * the cache grew without bound and a long game on a large map ran out of
 * script memory around its 85th year.
 */
{
	const baseOnGlobalOwnershipChanged = ModifiersManager.prototype.OnGlobalOwnershipChanged;

	ModifiersManager.prototype.OnGlobalOwnershipChanged = function(msg)
	{
		if (msg.to == INVALID_PLAYER)
		{
			for (const cache of this.cachedValues.values())
				cache.delete(msg.entity);
			return;
		}
		baseOnGlobalOwnershipChanged.call(this, msg);
	};

	Engine.ReRegisterComponentType(IID_ModifiersManager, "ModifiersManager", ModifiersManager);
}
