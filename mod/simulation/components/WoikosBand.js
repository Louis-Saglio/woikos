/**
 * A band of Mesolithic hunter-gatherers, on its camp entity (owned by gaia).
 * The band hunts game around its camp, moves its camp every few years away
 * from the villages, and keeps an attitude towards each village: villages
 * that crowd its forest make it hostile (it raids them), trade and marriage
 * make it friendly (it gives brides). Settled once a year by the ecosystem.
 *
 * Rules: simulation/data/woikos/foragers.json.
 */
function WoikosBand() {}

WoikosBand.prototype.Schema =
	"<a:help>A hunter-gatherer band camping here. Rules: simulation/data/woikos/foragers.json.</a:help>" +
	"<empty/>";

WoikosBand.prototype.Init = function()
{
	this.members = [];
	// Player ID -> attitude in [0, 1].
	this.attitude = {};
	this.moveYear = undefined;
	this.lastMarriage = -Infinity;
	this.replacement = 0;
	Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem)?.AddBand(this.entity);
};

WoikosBand.prototype.OnDestroy = function()
{
	Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem)?.RemoveBand(this.entity);
};

WoikosBand.prototype.GetData = function()
{
	return WoikosData("foragers");
};

WoikosBand.prototype.GetYear = function()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear();
};

/**
 * The band's people appear around its camp (map start, or when the camp moves
 * with nobody left).
 */
WoikosBand.prototype.Populate = function(count)
{
	const position = WoikosPosition(this.entity);
	if (!position)
		return;
	for (let i = 0; i < count; ++i)
	{
		const point = WoikosRandomPointAround(position, 6, 14) ?? position;
		const member = WoikosSpawn(this.GetData().Band.Person, point, 0);
		if (member != INVALID_ENTITY)
			this.members.push(member);
	}
};

WoikosBand.prototype.OnGlobalInitGame = function()
{
	const size = this.GetData().Band.Size;
	this.Populate(randIntInclusive(size[0], size[1]));
	this.moveYear = this.DrawMoveYear();
};

WoikosBand.prototype.DrawMoveYear = function()
{
	const years = this.GetData().Band.MoveYears;
	return Math.floor(this.GetYear()) + randIntInclusive(years[0], years[1]);
};

WoikosBand.prototype.GetMembers = function()
{
	this.members = this.members.filter(member => Engine.QueryInterface(member, IID_Health)?.GetHitpoints() > 0);
	return this.members;
};

WoikosBand.prototype.GetAttitude = function(player)
{
	return this.attitude[player] ?? this.GetData().Attitude.Start;
};

WoikosBand.prototype.ChangeAttitude = function(player, change)
{
	this.attitude[player] = Math.max(0, Math.min(1, this.GetAttitude(player) + change));
};

/**
 * @return {string} - "hostile", "wary" or "friendly".
 */
WoikosBand.prototype.GetMood = function(player)
{
	const attitude = this.GetData().Attitude;
	const value = this.GetAttitude(player);
	return value < attitude.Hostile ? "hostile" : value < attitude.Friendly ? "wary" : "friendly";
};

WoikosBand.prototype.GetVillagePlayers = function()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager).GetActivePlayers();
};

/**
 * Yearly: hunt, attitudes, raids, newcomers, and now and then a move.
 */
WoikosBand.prototype.Settle = function()
{
	const position = WoikosPosition(this.entity);
	if (!position)
		return;
	const data = this.GetData();
	const members = this.GetMembers();

	this.Hunt(position, members.length);
	this.SettleAttitudes(position);
	for (const player of this.GetVillagePlayers())
		if (this.GetMood(player) == "hostile" && randBool(data.Attitude.RaidChance))
			this.Raid(player, position);

	this.replacement += data.Band.ReplaceRate;
	if (this.replacement >= 1 && members.length < data.Band.Size[0])
	{
		this.Populate(1);
		this.replacement = 0;
	}

	if (this.GetYear() >= this.moveYear)
		this.Move(position);
	else
		this.Roam(position);
};

/**
 * The band lives on game: it takes animals around its camp.
 */
WoikosBand.prototype.Hunt = function(position, people)
{
	const band = this.GetData().Band;
	const count = WoikosRandomCount(people * band.GamePerPerson);
	if (!count)
		return;
	const cmpEcosystem = Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem);
	const game = WoikosEntitiesAround(position, band.Range, [0], IID_WoikosAnimal).filter(animal =>
		band.Game.indexOf(Engine.QueryInterface(animal, IID_WoikosAnimal).GetSpecies()) != -1);
	for (const animal of game.slice(0, count))
	{
		cmpEcosystem?.CountEvent("hunted", Engine.QueryInterface(animal, IID_WoikosAnimal).GetSpecies());
		Engine.DestroyEntity(animal);
	}
};

/**
 * Villages that build in the band's forest wear its patience; time heals.
 */
WoikosBand.prototype.SettleAttitudes = function(position)
{
	const data = this.GetData();
	for (const player of this.GetVillagePlayers())
	{
		const structures = WoikosEntitiesAround(position, data.Band.Range, [player], IID_BuildRestrictions).length;
		const before = this.GetMood(player);
		const value = this.GetAttitude(player);
		const recovery = Math.sign(data.Attitude.Start - value) * Math.min(Math.abs(data.Attitude.Start - value), data.Attitude.Recovery);
		this.ChangeAttitude(player, recovery - structures * data.Attitude.Pressure);
		const after = this.GetMood(player);
		if (after != before)
			WoikosNotify([player], {
				"hostile": "The hunter-gatherers have turned hostile: they will raid the village.",
				"wary": "The hunter-gatherers are wary of the village.",
				"friendly": "The hunter-gatherers are friendly towards the village."
			}[after]);
	}
};

/**
 * Sends a few of the band against the village's nearest livestock or people;
 * the raiders strike, then walk back to the camp.
 */
WoikosBand.prototype.Raid = function(player, position)
{
	const attitude = this.GetData().Attitude;
	const targets = WoikosEntitiesAround(position, attitude.RaidRange, [player], IID_WoikosAnimal);
	const target = targets.length ? targets[0] : WoikosEntitiesAround(position, attitude.RaidRange, [player], IID_WoikosPerson)[0];
	if (target === undefined)
		return;
	const raiders = this.GetMembers().slice(0, attitude.RaidSize);
	for (const raider of raiders)
	{
		const cmpUnitAI = Engine.QueryInterface(raider, IID_UnitAI);
		if (!cmpUnitAI)
			continue;
		cmpUnitAI.Attack(target, false, false);
		cmpUnitAI.Walk(position.x, position.y, true);
	}
	if (raiders.length)
		WoikosNotify([player], "Hunter-gatherers are raiding the village!");
};

/**
 * Members wander about the camp.
 */
WoikosBand.prototype.Roam = function(position)
{
	const range = this.GetData().Band.RoamRange;
	for (const member of this.GetMembers())
	{
		const cmpUnitAI = Engine.QueryInterface(member, IID_UnitAI);
		if (!cmpUnitAI || !cmpUnitAI.IsIdle())
			continue;
		const point = WoikosRandomPointAround(position, 4, range);
		if (point && WoikosHeightAboveWater(point) >= 0)
			cmpUnitAI.Walk(point.x, point.y, false);
	}
};

/**
 * Moves the camp to a forest spot far from the villages; the band walks there.
 */
WoikosBand.prototype.Move = function(position)
{
	const band = this.GetData().Band;
	const players = this.GetVillagePlayers();
	const cmpEcosystem = Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem);
	for (let attempt = 0; attempt < 20; ++attempt)
	{
		const point = WoikosRandomPointAround(position, band.MoveDistance[0], band.MoveDistance[1], 40);
		if (!point || WoikosHeightAboveWater(point) < 2 ||
			WoikosEntitiesAround(point, band.VillageDistance, players, IID_BuildRestrictions).length ||
			(cmpEcosystem && cmpEcosystem.GetTreeCover(point) < 0.3))
			continue;
		const camp = WoikosSpawn(band.Camp, point, 0);
		if (camp == INVALID_ENTITY)
			continue;
		if (!WoikosKeepIfPlaceable(camp))
			continue;
		Engine.QueryInterface(camp, IID_WoikosBand).TakeOver(this);
		Engine.DestroyEntity(this.entity);
		return;
	}
	// Nowhere to go: try again next year.
	this.moveYear = Math.floor(this.GetYear()) + 1;
};

/**
 * A new camp inherits the band: its people walk to it.
 */
WoikosBand.prototype.TakeOver = function(previous)
{
	this.members = previous.GetMembers();
	this.attitude = clone(previous.attitude);
	this.lastMarriage = previous.lastMarriage;
	this.replacement = previous.replacement;
	this.moveYear = this.DrawMoveYear();
	const position = WoikosPosition(this.entity);
	for (const member of this.members)
	{
		const point = WoikosRandomPointAround(position, 4, 12) ?? position;
		Engine.QueryInterface(member, IID_UnitAI)?.Walk(point.x, point.y, false);
	}
	if (!this.members.length)
		this.Populate(this.GetData().Band.Size[0]);
};

/**
 * A village's people hurt a forager.
 */
WoikosBand.prototype.ReportAttack = function(player)
{
	if (player > 0)
		this.ChangeAttitude(player, -this.GetData().Attitude.Attack);
};

/**
 * Whether one of the player's people stands within reach of the camp.
 */
WoikosBand.prototype.IsReachedBy = function(player)
{
	const position = WoikosPosition(this.entity);
	return !!position && WoikosEntitiesAround(position, this.GetData().Exchange.Reach, [player], IID_WoikosPerson).some(person =>
		Engine.QueryInterface(person, IID_WoikosPerson).GetStage() != "child");
};

/**
 * @return {string|undefined} - Why the player cannot make the deal or marriage, or undefined.
 */
WoikosBand.prototype.CheckExchange = function(player, give)
{
	if (this.GetMood(player) == "hostile")
		return "hostile";
	if (!this.IsReachedBy(player))
		return "far";
	const stock = QueryPlayerIDInterface(player).GetResourceCounts();
	if (Object.keys(give).some(type => stock[type] < give[type]))
		return "resources";
	return undefined;
};

WoikosBand.prototype.Pay = function(player, give, get)
{
	const cmpPlayer = QueryPlayerIDInterface(player);
	for (const type in give)
		cmpPlayer.AddResource(type, -give[type]);
	for (const type in get ?? {})
		cmpPlayer.AddResource(type, get[type]);
};

WoikosBand.prototype.Trade = function(player, index)
{
	const deal = this.GetData().Exchange.Deals[index];
	if (!deal || this.CheckExchange(player, deal.Give))
		return false;
	this.Pay(player, deal.Give, deal.Get);
	this.ChangeAttitude(player, this.GetData().Attitude.Trade);
	return true;
};

/**
 * @return {string|undefined} - Why no bride can be had now, or undefined.
 */
WoikosBand.prototype.CheckMarriage = function(player)
{
	const marriage = this.GetData().Marriage;
	if (this.GetMood(player) != "friendly")
		return "notFriendly";
	if (this.GetYear() < this.lastMarriage + marriage.Cooldown)
		return "cooldown";
	if (!this.GetMembers().length)
		return "nobody";
	return this.CheckExchange(player, marriage.Give);
};

/**
 * A young woman of the band joins the village; a member of the band leaves it.
 * @return {number} - The new villager, or INVALID_ENTITY.
 */
WoikosBand.prototype.Marry = function(player)
{
	if (this.CheckMarriage(player))
		return INVALID_ENTITY;
	const data = this.GetData();
	const leaving = this.GetMembers().pop();
	const point = WoikosPosition(leaving) ?? WoikosPosition(this.entity);
	Engine.DestroyEntity(leaving);

	const civ = QueryPlayerIDInterface(player, IID_Identity).GetCiv();
	const bride = WoikosSpawn(WoikosPersonTemplate("units/" + civ + "/person", "female", "adult"), point, player);
	if (bride == INVALID_ENTITY)
		return bride;
	const cmpPerson = Engine.QueryInterface(bride, IID_WoikosPerson);
	cmpPerson.Setup({ "age": randFloat(data.Marriage.Age[0], data.Marriage.Age[1]), "skills": data.Marriage.Skills });
	cmpPerson.SetName(pickRandom(data.Names));
	this.Pay(player, data.Marriage.Give);
	this.ChangeAttitude(player, data.Attitude.Marriage);
	this.lastMarriage = this.GetYear();
	WoikosNotify([player], "%(name)s of the hunter-gatherers has married into the village.", { "name": cmpPerson.GetName() });
	return bride;
};

/**
 * @return {Object} - What the GUI shows to a player about the band.
 */
WoikosBand.prototype.GetState = function(player)
{
	const data = this.GetData();
	return {
		"people": this.GetMembers().length,
		"mood": player > 0 ? this.GetMood(player) : undefined,
		"deals": data.Exchange.Deals.map((deal, index) => ({
			"index": index,
			"name": deal.Name,
			"give": deal.Give,
			"get": deal.Get,
			"blocked": player > 0 ? this.CheckExchange(player, deal.Give) : "observer"
		})),
		"marriage": {
			"give": data.Marriage.Give,
			"blocked": player > 0 ? this.CheckMarriage(player) : "observer"
		}
	};
};

Engine.RegisterComponentType(IID_WoikosBand, "WoikosBand", WoikosBand);
