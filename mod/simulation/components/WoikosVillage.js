/**
 * A player's village: its people eat, are born, grow old and die; its food
 * keeps or spoils; its stone tools wear out with work. Lives on the player
 * entity and is settled by the calendar, one slice of the year at a time:
 * each person is settled once a year in the slice of its person id, the
 * food is eaten slice by slice, and the year's balance is closed in slice 0.
 *
 * Rules: simulation/data/woikos/demography.json and skills.json.
 */
function WoikosVillage() {}

WoikosVillage.prototype.Schema =
	"<a:help>Demography, food and tool wear of a player's village.</a:help>" +
	"<empty/>";

WoikosVillage.prototype.HISTORY_LENGTH = 400;

WoikosVillage.prototype.Init = function()
{
	this.yearEaten = 0;
	this.yearNeeded = 0;
	this.foodRatio = 1;
	this.toolDebt = 0;
	this.noTools = false;
	this.hungry = false;
	this.events = this.NewEvents();
	this.history = [];
};

/**
 * The founders arrive with what they carry: Woikos's own starting resources.
 */
WoikosVillage.prototype.OnGlobalInitGame = function()
{
	const cmpPlayer = Engine.QueryInterface(this.entity, IID_Player);
	const starting = WoikosData("demography").StartingResources;
	for (const type of Resources.GetCodes())
		cmpPlayer.AddResource(type, (starting[type] ?? 0) - cmpPlayer.GetResourceCounts()[type]);
};

WoikosVillage.prototype.NewEvents = function()
{
	return { "births": 0, "deaths": 0, "starved": 0, "killed": 0, "seized": 0, "spoiled": 0 };
};

/**
 * Counts one event of the year (see NewEvents).
 */
WoikosVillage.prototype.CountEvent = function(event, count = 1)
{
	this.events[event] += count;
};

WoikosVillage.prototype.GetPlayerID = function()
{
	return Engine.QueryInterface(this.entity, IID_Player).GetPlayerID();
};

WoikosVillage.prototype.IsActive = function()
{
	return Engine.QueryInterface(this.entity, IID_Player).IsActive();
};

WoikosVillage.prototype.GetOwnEntities = function(iid)
{
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	return cmpRangeManager.GetEntitiesByPlayer(this.GetPlayerID()).filter(entity => Engine.QueryInterface(entity, iid));
};

WoikosVillage.prototype.GetPersons = function()
{
	return this.GetOwnEntities(IID_WoikosPerson);
};

WoikosVillage.prototype.GetYear = function()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear();
};

/**
 * Called by the calendar once per slice of the year.
 */
WoikosVillage.prototype.Settle = function(slice, slices, year)
{
	if (!this.IsActive())
		return;

	if (slice == 0 && year > 0)
		this.CloseYear(year - 1);

	const persons = this.GetPersons();
	this.Eat(persons, slices);

	const room = this.GetRoom();
	let population = persons.length;
	for (const entity of persons)
	{
		const cmpPerson = Engine.QueryInterface(entity, IID_WoikosPerson);
		if (cmpPerson.GetId() % slices != slice)
			continue;
		if (this.SettleDeath(entity, cmpPerson))
			continue;
		if (population < room && this.SettleBirth(entity, cmpPerson))
			++population;
		cmpPerson.UpdateTeaching();
		const stage = cmpPerson.GetStageForAge();
		if (stage != cmpPerson.GetStage())
			cmpPerson.Become(stage, cmpPerson.GetRole());
	}

	for (const entity of this.GetOwnEntities(IID_WoikosHouse))
		if (entity % slices == slice)
			Engine.QueryInterface(entity, IID_WoikosHouse).Settle();
	for (const entity of this.GetOwnEntities(IID_WoikosField))
		if (entity % slices == slice)
			Engine.QueryInterface(entity, IID_WoikosField).Settle();
};

// Food

WoikosVillage.prototype.Eat = function(persons, slices)
{
	let needed = 0;
	for (const entity of persons)
		needed += Engine.QueryInterface(entity, IID_WoikosPerson).GetFoodPerYear() / slices;
	const cmpPlayer = Engine.QueryInterface(this.entity, IID_Player);
	const eaten = Math.min(needed, cmpPlayer.GetResourceCounts().food);
	cmpPlayer.AddResource("food", -eaten);
	this.yearEaten += eaten;
	this.yearNeeded += needed;
};

/**
 * @return {number} - Food the village eats in a year at its current size.
 */
WoikosVillage.prototype.GetFoodNeed = function()
{
	let needed = 0;
	for (const entity of this.GetPersons())
		needed += Engine.QueryInterface(entity, IID_WoikosPerson).GetFoodPerYear();
	return needed;
};

WoikosVillage.prototype.GetStorageCapacity = function()
{
	let capacity = WoikosData("demography").Storage.Base;
	for (const entity of this.GetOwnEntities(IID_WoikosStore))
		capacity += Engine.QueryInterface(entity, IID_WoikosStore).GetCapacity();
	return capacity;
};

/**
 * Settles the food balance of the year that ends: famine, spoilage, history.
 */
WoikosVillage.prototype.CloseYear = function(year)
{
	this.foodRatio = this.yearNeeded ? this.yearEaten / this.yearNeeded : 1;
	this.yearEaten = 0;
	this.yearNeeded = 0;

	const famine = WoikosData("demography").Famine;
	if (this.foodRatio < famine.SevereRatio)
		this.Starve(famine);
	this.SetHungry(this.foodRatio < famine.WorkPenaltyRatio);
	this.Spoil();

	this.history.push(this.GetCensus(year));
	if (this.history.length > this.HISTORY_LENGTH)
		this.history.shift();
	this.events = this.NewEvents();
};

/**
 * Under real famine, the weakest die first: young children, then elders,
 * then adolescents, then adults.
 */
WoikosVillage.prototype.Starve = function(famine)
{
	const persons = this.GetPersons().map(entity => ({
		"entity": entity,
		"cmp": Engine.QueryInterface(entity, IID_WoikosPerson)
	}));
	const rank = { "child": 0, "elder": 1, "adolescent": 2, "adult": 3 };
	persons.sort((a, b) => {
		const stageA = a.cmp.GetStage();
		const stageB = b.cmp.GetStage();
		if (stageA != stageB)
			return rank[stageA] - rank[stageB];
		const byAge = stageA == "child" ? a.cmp.GetAge() - b.cmp.GetAge() : b.cmp.GetAge() - a.cmp.GetAge();
		return byAge || a.cmp.GetId() - b.cmp.GetId();
	});
	const deaths = Math.round(famine.Lethality * (1 - this.foodRatio) * persons.length);
	const names = [];
	for (const person of persons.slice(0, deaths))
	{
		names.push(person.cmp.GetName());
		this.Kill(person.entity);
		++this.events.starved;
	}
	if (names.length)
		WoikosNotify([this.GetPlayerID()], "Famine: %(names)s died of hunger.", { "names": names.join(", ") });
};

WoikosVillage.prototype.SetHungry = function(hungry)
{
	if (hungry == this.hungry)
		return;
	this.hungry = hungry;
	const cmpModifiersManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_ModifiersManager);
	if (!hungry)
	{
		cmpModifiersManager.RemoveAllModifiers("woikos/famine", this.entity);
		return;
	}
	const penalty = WoikosData("demography").Famine.WorkPenalty;
	const modifiers = { "Builder/Rate": [{ "affects": ["Person"], "multiply": penalty }] };
	for (const type in WoikosData("skills").ResourceActivity)
		modifiers["ResourceGatherer/Rates/" + type] = [{ "affects": ["Person"], "multiply": penalty }];
	cmpModifiersManager.AddModifiers("woikos/famine", modifiers, this.entity);
	WoikosNotify([this.GetPlayerID()], "The village is starving: work slows down.");
};

WoikosVillage.prototype.Spoil = function()
{
	const cmpPlayer = Engine.QueryInterface(this.entity, IID_Player);
	const excess = cmpPlayer.GetResourceCounts().food - this.GetStorageCapacity();
	if (excess <= 0)
		return;
	const spoiled = excess * WoikosData("demography").Storage.SpoilageRate;
	cmpPlayer.AddResource("food", -spoiled);
	this.events.spoiled = spoiled;
};

// Births and deaths

/**
 * @return {boolean} - Whether the person died.
 */
WoikosVillage.prototype.SettleDeath = function(entity, cmpPerson)
{
	const mortality = WoikosData("demography").Mortality;
	const age = cmpPerson.GetAge();

	const oldAge = cmpPerson.SettleOldAge(mortality.OldAge);
	if (oldAge == "dies")
	{
		WoikosNotify([this.GetPlayerID()], "%(name)s died of old age, at %(age)s.", { "name": cmpPerson.GetName(), "age": Math.floor(age) });
		this.Kill(entity);
		return true;
	}
	if (oldAge == "warning")
		WoikosNotify([this.GetPlayerID()], "%(name)s is getting old.", { "name": cmpPerson.GetName() });

	const band = mortality.ByAge.find(entry => age < entry.MaxAge);
	let rate = band.Rate * (Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosClimate)?.GetFactor("Mortality") ?? 1);
	if (cmpPerson.GetStage() == "child")
		rate += WoikosData("demography").Famine.ChildMortalityBonus * Math.max(0, 1 - this.foodRatio);
	if (!randBool(Math.min(1, rate)))
		return false;

	WoikosNotify([this.GetPlayerID()], cmpPerson.GetStage() == "child" ? "%(name)s, a child, fell ill and died." : "%(name)s fell ill and died.",
		{ "name": cmpPerson.GetName() });
	this.Kill(entity);
	return true;
};

WoikosVillage.prototype.Kill = function(entity)
{
	++this.events.deaths;
	Engine.QueryInterface(entity, IID_WoikosPerson)?.MarkNaturalDeath();
	const cmpHealth = Engine.QueryInterface(entity, IID_Health);
	if (cmpHealth)
		cmpHealth.Kill();
	else
		Engine.DestroyEntity(entity);
};

/**
 * A fertile woman may give birth, more rarely when food was short last year.
 * @return {boolean} - Whether a child was born.
 */
WoikosVillage.prototype.SettleBirth = function(entity, cmpPerson)
{
	const fertility = WoikosData("demography").Fertility;
	const age = cmpPerson.GetAge();
	if (cmpPerson.GetSex() != "female" || age < fertility.MinAge || age >= fertility.MaxAge)
		return false;

	const fed = Math.max(0, Math.min(1, (this.foodRatio - fertility.MinFoodRatio) / (1 - fertility.MinFoodRatio)));
	if (!randBool(fed / fertility.BirthInterval))
		return false;

	const position = this.GetPersonPosition(entity);
	const point = position && WoikosRandomPointAround(position, 1, 3);
	if (!point)
		return false;

	const sex = randBool(0.5) ? "female" : "male";
	const child = WoikosSpawn(WoikosPersonTemplate(cmpPerson.GetBase(), sex, "child"), point, this.GetPlayerID());
	if (child == INVALID_ENTITY)
		return false;
	const cmpChild = Engine.QueryInterface(child, IID_WoikosPerson);
	cmpChild.Setup({ "age": 0, "mother": cmpPerson.GetName(), "skills": {} });
	++this.events.births;
	WoikosNotify([this.GetPlayerID()], "%(mother)s gave birth to %(child)s.", { "mother": cmpPerson.GetName(), "child": cmpChild.GetName() });
	return true;
};

/**
 * Position of a person, or of the building sheltering it.
 */
WoikosVillage.prototype.GetPersonPosition = function(entity)
{
	const position = WoikosPosition(entity);
	if (position)
		return position;
	const holder = Engine.QueryInterface(entity, IID_Garrisonable)?.HolderID();
	return holder ? WoikosPosition(holder) : undefined;
};

/**
 * Room for people in the houses that have water.
 */
WoikosVillage.prototype.GetRoom = function()
{
	let room = 0;
	for (const entity of this.GetOwnEntities(IID_WoikosHouse))
		room += Engine.QueryInterface(entity, IID_WoikosHouse).GetRoom();
	return room;
};

// Tools

/**
 * Work wears stone tools: the stone stock pays for it. Without stone, the
 * village falls back on makeshift tools until stone comes in again.
 */
WoikosVillage.prototype.WearTools = function(activity, seconds)
{
	const wear = WoikosData("skills").Activities[activity].Wear;
	if (!wear)
		return;
	const cmpPlayer = Engine.QueryInterface(this.entity, IID_Player);
	if (this.noTools)
	{
		if (cmpPlayer.GetResourceCounts().stone >= 1)
			this.SetNoTools(false);
		return;
	}
	this.toolDebt += wear * seconds;
	if (this.toolDebt < 1)
		return;
	const due = Math.floor(this.toolDebt);
	if (cmpPlayer.GetResourceCounts().stone < due)
	{
		this.toolDebt = 0;
		this.SetNoTools(true);
		return;
	}
	cmpPlayer.AddResource("stone", -due);
	this.toolDebt -= due;
};

WoikosVillage.prototype.SetNoTools = function(noTools)
{
	this.noTools = noTools;
	const cmpModifiersManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_ModifiersManager);
	if (!noTools)
	{
		cmpModifiersManager.RemoveAllModifiers("woikos/notools", this.entity);
		return;
	}
	const skills = WoikosData("skills");
	const modifiers = {
		"Builder/Rate": [{ "affects": ["Person"], "multiply": skills.NoToolsOutput }],
		"Attack/Ranged/Damage/Pierce": [{ "affects": ["Person"], "multiply": skills.NoToolsPierce }]
	};
	for (const type in skills.ResourceActivity)
		if (skills.Activities[skills.ResourceActivity[type]].Wear)
			modifiers["ResourceGatherer/Rates/" + type] = [{ "affects": ["Person"], "multiply": skills.NoToolsOutput }];
	cmpModifiersManager.AddModifiers("woikos/notools", modifiers, this.entity);
	WoikosNotify([this.GetPlayerID()], "No stone left: tools are worn out and makeshift ones slow the work.");
};

// State

/**
 * @return {Object} - Counts of the village now, for the history and the GUI.
 */
WoikosVillage.prototype.GetCensus = function(year)
{
	const fertility = WoikosData("demography").Fertility;
	const census = {
		"year": year,
		"population": 0,
		"stages": { "child": 0, "adolescent": 0, "adult": 0, "elder": 0 },
		"fertileWomen": 0,
		"foodRatio": this.foodRatio,
		"food": Engine.QueryInterface(this.entity, IID_Player).GetResourceCounts().food,
		"events": clone(this.events)
	};
	for (const entity of this.GetPersons())
	{
		const cmpPerson = Engine.QueryInterface(entity, IID_WoikosPerson);
		++census.population;
		++census.stages[cmpPerson.GetStage()];
		const age = cmpPerson.GetAge();
		if (cmpPerson.GetSex() == "female" && age >= fertility.MinAge && age < fertility.MaxAge)
			++census.fertileWomen;
	}
	return census;
};

WoikosVillage.prototype.GetPopulation = function()
{
	return this.GetPersons().length;
};

WoikosVillage.prototype.GetState = function()
{
	const state = this.GetCensus(Math.floor(this.GetYear()));
	state.room = this.GetRoom();
	state.foodNeed = this.GetFoodNeed();
	state.storage = this.GetStorageCapacity();
	state.noTools = this.noTools;
	state.hungry = this.hungry;
	state.lastYear = this.history.length ? this.history[this.history.length - 1] : undefined;
	return state;
};

WoikosVillage.prototype.GetHistory = function()
{
	return this.history;
};

Engine.RegisterComponentType(IID_WoikosVillage, "WoikosVillage", WoikosVillage);
