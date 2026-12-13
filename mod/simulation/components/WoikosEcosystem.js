/**
 * The living landscape: plants that grow, seed and die, animals that breed up
 * to what their habitat carries, move in herds, avoid villages, and wolves
 * that hunt them.
 *
 * Hunter-gatherer bands (WoikosBand) are part of it too.
 *
 * Every plant and animal is settled once a game year, in the calendar slice
 * of its entity id, so the yearly work is spread over the year. Nothing here
 * is an abstract map grid: the state of the ecosystem is the entities
 * themselves (a plant's stage is its template), plus the herds.
 *
 * All rates: simulation/data/woikos/ecosystem.json.
 */
function WoikosEcosystem() {}

WoikosEcosystem.prototype.Schema =
	"<a:component type='system'/><empty/>";

WoikosEcosystem.prototype.Init = function()
{
	this.slices = WoikosData("calendar").Slices;
	// Per calendar slice, the set of entities settled in it: { [entity]: true }.
	this.plants = [];
	this.animals = [];
	for (let i = 0; i < this.slices; ++i)
	{
		this.plants.push({});
		this.animals.push({});
	}
	// Herd id -> { "species", "members": entity[] (the first one leads),
	// "prey": entity being hunted (predators), "eaten": food eaten this year,
	// "fed": fed ratio of the last year }.
	this.herds = {};
	this.nextHerd = 1;
	this.ticks = 0;
	this.events = this.NewEvents();
	this.lastEvents = undefined;
	// Hunter-gatherer band camps (WoikosBand).
	this.bands = [];
	// Wild species -> animals the map carries (habitat survey) and animals on it.
	this.capacity = {};
	this.population = {};
};

WoikosEcosystem.prototype.AddBand = function(entity)
{
	this.bands.push(entity);
};

WoikosEcosystem.prototype.RemoveBand = function(entity)
{
	this.bands = this.bands.filter(band => band != entity);
};

WoikosEcosystem.prototype.GetBands = function()
{
	return this.bands;
};

/**
 * Counts of the year's animal events by species, for the census.
 */
WoikosEcosystem.prototype.NewEvents = function()
{
	return { "births": {}, "deaths": {}, "killed": {}, "hunted": {}, "immigrants": {}, "seeds": {}, "saplings": {} };
};

WoikosEcosystem.prototype.CountEvent = function(event, species, count = 1)
{
	this.events[event][species] = (this.events[event][species] ?? 0) + count;
};

WoikosEcosystem.prototype.AddPlant = function(entity)
{
	this.plants[entity % this.slices][entity] = true;
};

WoikosEcosystem.prototype.RemovePlant = function(entity)
{
	delete this.plants[entity % this.slices][entity];
};

WoikosEcosystem.prototype.AddAnimal = function(entity)
{
	this.animals[entity % this.slices][entity] = true;
};

WoikosEcosystem.prototype.RemoveAnimal = function(entity)
{
	delete this.animals[entity % this.slices][entity];
	const herdId = Engine.QueryInterface(entity, IID_WoikosAnimal)?.GetHerd();
	const herd = herdId && this.herds[herdId];
	if (!herd)
		return;
	herd.members = herd.members.filter(member => member != entity);
	if (!herd.members.length)
		delete this.herds[herdId];
};

/**
 * Gathers the wild animals placed by the map into herds of their species.
 */
WoikosEcosystem.prototype.OnGlobalInitGame = function()
{
	for (const bucket of this.animals)
		for (const key of Object.keys(bucket))
		{
			const entity = +key;
			const cmpAnimal = Engine.QueryInterface(entity, IID_WoikosAnimal);
			if (cmpAnimal.GetHerd() || this.IsDomestic(entity))
				continue;
			const herdId = this.NewHerd(cmpAnimal.GetSpecies(), [entity]);
			const data = cmpAnimal.GetSpeciesData();
			const position = WoikosPosition(entity);
			if (!position)
				continue;
			for (const other of WoikosEntitiesAround(position, data.Herd.Cohesion, [0], IID_WoikosAnimal))
			{
				if (this.herds[herdId].members.length >= data.Herd.Max)
					break;
				const cmpOther = Engine.QueryInterface(other, IID_WoikosAnimal);
				if (!cmpOther.GetHerd() && cmpOther.GetSpecies() == cmpAnimal.GetSpecies())
					this.JoinHerd(other, herdId);
			}
		}
};

WoikosEcosystem.prototype.NewHerd = function(species, members)
{
	const herdId = this.nextHerd++;
	this.herds[herdId] = { "species": species, "members": [], "prey": INVALID_ENTITY, "eaten": 0, "fed": 1 };
	for (const member of members)
		this.JoinHerd(member, herdId);
	return herdId;
};

WoikosEcosystem.prototype.JoinHerd = function(entity, herdId)
{
	Engine.QueryInterface(entity, IID_WoikosAnimal).SetHerd(herdId);
	this.herds[herdId].members.push(entity);
};

WoikosEcosystem.prototype.IsDomestic = function(entity)
{
	return !!Engine.QueryInterface(entity, IID_WoikosAnimal).GetSpeciesData().Domestic;
};

WoikosEcosystem.prototype.GetClimateFactor = function(factor)
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosClimate)?.GetFactor(factor) ?? 1;
};

WoikosEcosystem.prototype.AllOwners = function()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager).GetAllPlayers();
};

/**
 * Called by the calendar once per slice.
 */
WoikosEcosystem.prototype.Settle = function(slice, slices)
{
	for (const key of Object.keys(this.plants[slice]))
		if (this.plants[slice][key])
			this.SettlePlant(+key);

	for (const key of Object.keys(this.animals[slice]))
		if (this.animals[slice][key])
			this.SettleAnimal(+key);

	if (slice == 0)
	{
		this.NewYear();
		this.SurveyHabitat();
	}
	if (slice == 1)
		this.Immigrate();
	if (slice == 2)
		for (const band of this.bands.slice())
			Engine.QueryInterface(band, IID_WoikosBand)?.Settle();

	const interval = WoikosData("ecosystem").HerdCheckInterval;
	for (const key of Object.keys(this.herds))
	{
		const herd = this.herds[key];
		if (herd && (herd.prey != INVALID_ENTITY || key % interval == this.ticks % interval))
			this.UpdateHerd(+key);
	}
	++this.ticks;
};

/**
 * Closes the predators' feeding year.
 */
WoikosEcosystem.prototype.NewYear = function()
{
	for (const key in this.herds)
	{
		const herd = this.herds[key];
		const predator = WoikosData("ecosystem").Animals[herd.species].Predator;
		if (!predator)
			continue;
		const needed = predator.FoodPerYear * herd.members.length;
		herd.fed = needed ? Math.min(1, herd.eaten / needed) : 1;
		herd.eaten = 0;
	}
	this.lastEvents = this.events;
	this.events = this.NewEvents();
};

/**
 * Surveys the map's habitat: how many animals of each wild species it
 * carries, from the tree cover sampled on a grid, and how many there are.
 * Wild births depend on the whole map's room for the species, so that the
 * populations settle at what the land carries; where animals live within the
 * map is left to their movements (herds disperse from crowded places).
 */
WoikosEcosystem.prototype.SurveyHabitat = function()
{
	const animals = WoikosData("ecosystem").Animals;
	const step = WoikosData("ecosystem").Habitat.SurveyStep;
	const size = WoikosMapSize();
	const circular = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).GetLosCircular();
	const centre = WoikosMapCentre();
	const cellKm2 = step * step / 1e6;
	const capacity = {};
	for (const species in animals)
		if (!animals[species].Domestic)
			capacity[species] = 0;
	for (let x = step / 2; x < size; x += step)
		for (let z = step / 2; z < size; z += step)
		{
			const point = new Vector2D(x, z);
			if (circular && point.distanceTo(centre) > size / 2 || WoikosHeightAboveWater(point) < 0)
				continue;
			const cover = this.GetTreeCover(point);
			for (const species in capacity)
				capacity[species] += animals[species].Density * cellKm2 * WoikosInterpolate(animals[species].Habitat, cover);
		}
	this.capacity = capacity;
	this.population = this.CountAnimals();
};

// Plants

WoikosEcosystem.prototype.SettlePlant = function(entity)
{
	const cmpPlant = Engine.QueryInterface(entity, IID_WoikosPlant);
	const position = WoikosPosition(entity);
	if (!cmpPlant || !position)
		return;

	const stage = cmpPlant.GetStageData();
	if (cmpPlant.GetStage() == "sapling" && (this.IsBrowsed(position) || this.IsFlooded(position)))
	{
		Engine.DestroyEntity(entity);
		return;
	}

	const growth = this.GetClimateFactor("Growth");
	if (stage.Seeds)
	{
		const seeds = WoikosRandomCount(stage.Seeds * growth);
		for (let i = 0; i < seeds; ++i)
			this.Seed(cmpPlant.GetSpecies(), position);
	}

	this.AgePlant(entity, cmpPlant, stage, growth);
};

/**
 * Moves a plant to its next stage, or removes it at the end of its life.
 * A plant being cut does not change; a partly cut one keeps the cut share
 * of its wood in its next stage.
 */
WoikosEcosystem.prototype.AgePlant = function(entity, cmpPlant, stage, growth)
{
	const cmpSupply = Engine.QueryInterface(entity, IID_ResourceSupply);
	if (cmpSupply && cmpSupply.GetNumGatherers())
		return;

	const rate = (stage.Grows ? growth : 1) / stage.MeanYears;
	if (!randBool(Math.min(1, rate)))
		return;

	if (!stage.Next)
	{
		Engine.DestroyEntity(entity);
		return;
	}
	const left = cmpSupply ? cmpSupply.GetCurrentAmount() / cmpSupply.GetMaxAmount() : 1;
	const species = WoikosData("ecosystem").Plants[cmpPlant.GetSpecies()];
	const next = ChangeEntityTemplate(entity, species.Stages[stage.Next].Template);
	// 0 A.D. hands the old amount over as is (ResourceSupply.OnEntityRenamed):
	// a young tree would become a mature one with a young tree's wood.
	const cmpNextSupply = Engine.QueryInterface(next, IID_ResourceSupply);
	if (cmpNextSupply)
		cmpNextSupply.SetAmount(cmpNextSupply.GetMaxAmount() * left);
};

/**
 * Herbivores browse saplings: each one nearby eats it with a yearly probability.
 */
WoikosEcosystem.prototype.IsBrowsed = function(position)
{
	const browsing = WoikosData("ecosystem").Browsing;
	let browsers = 0;
	for (const animal of WoikosEntitiesAround(position, browsing.Radius, this.AllOwners(), IID_WoikosAnimal))
		if (Engine.QueryInterface(animal, IID_WoikosAnimal).GetSpeciesData().Browser)
			++browsers;
	return browsers > 0 && randBool(1 - Math.pow(1 - browsing.Rate, browsers));
};

/**
 * Floods kill saplings on low ground, more in wet phases.
 */
WoikosEcosystem.prototype.IsFlooded = function(position)
{
	const flooding = WoikosData("ecosystem").Flooding;
	const height = flooding.Height * this.GetClimateFactor("Floods");
	return WoikosHeightAboveWater(position) < height && randBool(flooding.Rate);
};

/**
 * Drops a seed of a species around a parent plant; it becomes a sapling if
 * it lands on free ground with enough light.
 * @return {boolean} - Whether a sapling took.
 */
WoikosEcosystem.prototype.Seed = function(species, parentPosition)
{
	const seeding = WoikosData("ecosystem").Seeding;
	const longRange = randBool(seeding.LongRangeChance);
	const point = WoikosRandomPointAround(parentPosition,
		longRange ? seeding.MaxRange : seeding.MinRange,
		longRange ? seeding.LongRange : seeding.MaxRange);
	this.CountEvent("seeds", species);
	if (!point || !this.IsFreeForSeed(species, point))
		return false;

	const sapling = WoikosData("ecosystem").Plants[species].Stages.sapling;
	const entity = WoikosSpawn(sapling.Template, point, 0);
	if (entity == INVALID_ENTITY || !WoikosKeepIfPlaceable(entity))
		return false;
	this.CountEvent("saplings", species);
	return true;
};

WoikosEcosystem.prototype.IsFreeForSeed = function(species, point)
{
	const seeding = WoikosData("ecosystem").Seeding;
	const neighbours = WoikosEntitiesAround(point, seeding.CrowdingRadius, [0], IID_WoikosPlant);
	if (neighbours.length)
	{
		const nearest = WoikosPosition(neighbours[0]);
		if (nearest && nearest.distanceTo(point) < seeding.Spacing)
			return false;
	}
	if (neighbours.length >= seeding.CrowdingMax)
		return false;
	if (WoikosData("ecosystem").Plants[species].Stages.mature.ShadeIntolerant &&
		this.CountCanopy(point, seeding.ShadeRadius) > seeding.ShadeMax)
		return false;
	return !WoikosEntitiesAround(point, seeding.StructureClearance, this.AllOwners(), IID_BuildRestrictions).length;
};

/**
 * How many canopy trees stand within a range of a point.
 */
WoikosEcosystem.prototype.CountCanopy = function(point, range)
{
	return WoikosEntitiesAround(point, range, [0], IID_WoikosPlant).filter(plant =>
		Engine.QueryInterface(plant, IID_WoikosPlant).GetStageData().Canopy).length;
};

/**
 * Tree cover around a point in [0, 1].
 */
WoikosEcosystem.prototype.GetTreeCover = function(position)
{
	const habitat = WoikosData("ecosystem").Habitat;
	return Math.min(1, WoikosEntitiesAround(position, habitat.Radius, [0], IID_WoikosPlant).length / habitat.FullCover);
};

// Animals

WoikosEcosystem.prototype.SettleAnimal = function(entity)
{
	const cmpAnimal = Engine.QueryInterface(entity, IID_WoikosAnimal);
	const position = WoikosPosition(entity);
	if (!cmpAnimal || !position)
		return;

	const data = cmpAnimal.GetSpeciesData();
	const herd = this.herds[cmpAnimal.GetHerd()];
	const fed = data.Predator && herd ? herd.fed : 1;

	let death = data.Death;
	if (data.Predator)
		death += (1 - fed) * data.Predator.StarvationDeath;
	if (randBool(Math.min(1, death)))
	{
		this.CountEvent("deaths", cmpAnimal.GetSpecies());
		Engine.DestroyEntity(entity);
		return;
	}

	// Livestock: room on the pasture around it; wild animals: room on the map.
	const species = cmpAnimal.GetSpecies();
	const localCapacity = this.GetCapacity(data, position);
	const crowd = this.CountConspecifics(entity, species, position, data.DensityRadius);
	let room;
	if (data.Domestic)
		room = localCapacity > 0 ? Math.max(0, 1 - crowd / localCapacity) : 0;
	else
		room = this.capacity[species] > 0 ? Math.max(0, 1 - (this.population[species] ?? 0) / this.capacity[species]) : 0;
	const births = WoikosRandomCount(data.Birth * this.GetClimateFactor("Breeding") * fed * room);
	for (let i = 0; i < births; ++i)
		this.GiveBirth(entity, cmpAnimal, position);

	if (!data.Domestic && herd && herd.members[0] == entity && crowd > localCapacity)
		this.MoveHerd(cmpAnimal.GetHerd(), position, WoikosData("ecosystem").Dispersal.MinDistance, WoikosData("ecosystem").Dispersal.MaxDistance);
};

/**
 * How many animals of a species the land within the species' density radius
 * carries, given the tree cover around the point.
 */
WoikosEcosystem.prototype.GetCapacity = function(data, position)
{
	const areaKm2 = Math.PI * data.DensityRadius * data.DensityRadius / 1e6;
	return data.Density * areaKm2 * WoikosInterpolate(data.Habitat, this.GetTreeCover(position));
};

WoikosEcosystem.prototype.CountConspecifics = function(entity, species, position, range)
{
	const owner = Engine.QueryInterface(entity, IID_Ownership).GetOwner();
	let count = 0;
	for (const other of WoikosEntitiesAround(position, range, [owner], IID_WoikosAnimal))
		if (Engine.QueryInterface(other, IID_WoikosAnimal).GetSpecies() == species)
			++count;
	return count;
};

WoikosEcosystem.prototype.GiveBirth = function(parent, cmpParent, position)
{
	const data = cmpParent.GetSpeciesData();
	const point = WoikosRandomPointAround(position, 2, 6);
	if (!point || WoikosHeightAboveWater(point) < 0)
		return;
	const owner = Engine.QueryInterface(parent, IID_Ownership).GetOwner();
	const young = WoikosSpawn(pickRandom(data.Templates), point, owner);
	if (young == INVALID_ENTITY)
		return;
	this.CountEvent("births", cmpParent.GetSpecies());

	const herdId = cmpParent.GetHerd();
	const herd = this.herds[herdId];
	if (!herd)
		return;
	if (herd.members.length < data.Herd.Max)
	{
		this.JoinHerd(young, herdId);
		return;
	}
	// A full herd splits: the newcomer leads half of it away.
	const leaving = herd.members.splice(Math.ceil(herd.members.length / 2));
	const newHerd = this.NewHerd(herd.species, [young].concat(leaving));
	this.MoveHerd(newHerd, position, WoikosData("ecosystem").Dispersal.MinDistance, WoikosData("ecosystem").Dispersal.MaxDistance);
};

/**
 * Sends a herd's leader to a random point at the given distance; the others follow.
 */
WoikosEcosystem.prototype.MoveHerd = function(herdId, from, minDistance, maxDistance, awayFrom)
{
	const herd = this.herds[herdId];
	if (!herd || !herd.members.length)
		return;
	let target;
	for (let attempt = 0; attempt < 8 && !target; ++attempt)
	{
		const point = WoikosRandomPointAround(from, minDistance, maxDistance, 24);
		if (point && WoikosHeightAboveWater(point) >= 0 && (!awayFrom || point.distanceTo(awayFrom) > from.distanceTo(awayFrom)))
			target = point;
	}
	if (target)
		Engine.QueryInterface(herd.members[0], IID_UnitAI)?.Walk(target.x, target.y, false);
};

/**
 * Wild species that run low on the map get newcomers from beyond its edges.
 */
WoikosEcosystem.prototype.Immigrate = function()
{
	const counts = this.CountAnimals();
	const km2 = WoikosMapAreaKm2();
	const animals = WoikosData("ecosystem").Animals;
	for (const species in animals)
	{
		const immigration = animals[species].Immigration;
		if (!immigration || (counts[species] ?? 0) >= immigration.BelowPerKm2 * km2 || !randBool(immigration.Chance))
			continue;
		const entry = WoikosRandomEdgePoint(16);
		if (!entry)
			continue;
		const members = [];
		const size = randIntInclusive(immigration.Herd[0], immigration.Herd[1]);
		for (let i = 0; i < size; ++i)
		{
			const point = WoikosRandomPointAround(entry, 0, 6) ?? entry;
			const animal = WoikosSpawn(pickRandom(animals[species].Templates), point, 0);
			if (animal != INVALID_ENTITY)
				members.push(animal);
		}
		if (!members.length)
			continue;
		this.CountEvent("immigrants", species, members.length);
		const herdId = this.NewHerd(species, members);
		const centre = WoikosMapCentre();
		const inward = Vector2D.add(entry, Vector2D.sub(centre, entry).normalize().mult(200));
		this.MoveHerd(herdId, inward, 0, 80);
	}
};

/**
 * Keeps a herd together, makes wild herds avoid villages, and runs the hunt
 * of predator packs.
 */
WoikosEcosystem.prototype.UpdateHerd = function(herdId)
{
	const herd = this.herds[herdId];
	const data = WoikosData("ecosystem").Animals[herd.species];
	const leaderPosition = WoikosPosition(herd.members[0]);
	if (!leaderPosition)
		return;

	if (data.Predator && this.Hunt(herdId, herd, data.Predator, leaderPosition))
		return;

	const avoidance = WoikosData("ecosystem").Avoidance;
	const players = this.AllOwners().filter(player => player != 0);
	const structures = WoikosEntitiesAround(leaderPosition, avoidance.Range, players, IID_BuildRestrictions);
	if (structures.length && this.IsIdle(herd.members[0]))
	{
		this.MoveHerd(herdId, leaderPosition, avoidance.Distance, avoidance.Distance * 1.5, WoikosPosition(structures[0]));
		return;
	}

	for (const member of herd.members.slice(1))
	{
		const position = WoikosPosition(member);
		if (!position || position.distanceTo(leaderPosition) <= data.Herd.Cohesion || !this.IsIdle(member))
			continue;
		const point = WoikosRandomPointAround(leaderPosition, 2, data.Herd.Cohesion / 2) || leaderPosition;
		Engine.QueryInterface(member, IID_UnitAI).Walk(point.x, point.y, false);
	}
};

/**
 * Whether an animal is free to be moved: roaming or grazing, not fleeing,
 * fighting or already walking somewhere.
 */
WoikosEcosystem.prototype.IsIdle = function(entity)
{
	const cmpUnitAI = Engine.QueryInterface(entity, IID_UnitAI);
	return !!cmpUnitAI && cmpUnitAI.GetCurrentState().startsWith("INDIVIDUAL.IDLE");
};

/**
 * A hungry pack picks the nearest prey and runs to it; the first wolf to
 * reach it kills it and the pack eats from the carcass.
 * @return {boolean} - Whether the pack is busy hunting.
 */
WoikosEcosystem.prototype.Hunt = function(herdId, herd, predator, leaderPosition)
{
	const yearFraction = (this.ticks % this.slices + 1) / this.slices;
	const needed = predator.FoodPerYear * herd.members.length * yearFraction;
	if (herd.prey == INVALID_ENTITY && herd.eaten >= predator.HungerThreshold * needed)
		return false;

	if (herd.prey == INVALID_ENTITY || !Engine.QueryInterface(herd.prey, IID_Health)?.GetHitpoints())
	{
		herd.prey = this.FindPrey(predator, leaderPosition);
		if (herd.prey == INVALID_ENTITY)
		{
			// Nothing in reach: the hungry pack ranges further.
			if (this.IsIdle(herd.members[0]))
				this.MoveHerd(herdId, leaderPosition, predator.HuntRange, 2 * predator.HuntRange);
			return false;
		}
	}

	const preyPosition = WoikosPosition(herd.prey);
	if (!preyPosition)
	{
		herd.prey = INVALID_ENTITY;
		return false;
	}

	for (const wolf of herd.members)
	{
		const position = WoikosPosition(wolf);
		if (position && position.distanceTo(preyPosition) <= predator.KillRange)
		{
			this.Kill(herd, herd.prey, preyPosition);
			return true;
		}
	}
	for (const wolf of herd.members)
		Engine.QueryInterface(wolf, IID_UnitAI)?.Walk(preyPosition.x, preyPosition.y, false);
	return true;
};

/**
 * Wild prey first, nearest first; livestock only when no wild prey is in
 * range and nobody guards it.
 */
WoikosEcosystem.prototype.FindPrey = function(predator, position)
{
	const candidates = WoikosEntitiesAround(position, predator.HuntRange, this.AllOwners(), IID_WoikosAnimal);
	const isPrey = entity => predator.Prey.indexOf(Engine.QueryInterface(entity, IID_WoikosAnimal).GetSpecies()) != -1;
	const wild = candidates.find(entity => isPrey(entity) && !this.IsDomestic(entity));
	if (wild)
		return wild;
	const players = this.AllOwners().filter(player => player != 0);
	const livestock = candidates.find(entity => {
		if (!isPrey(entity) || !this.IsDomestic(entity))
			return false;
		const livestockPosition = WoikosPosition(entity);
		return livestockPosition && !WoikosEntitiesAround(livestockPosition, predator.GuardRange, players, IID_WoikosPerson).length;
	});
	return livestock ?? INVALID_ENTITY;
};

/**
 * Kills the prey; the pack eats what it needs from the carcass and leaves the rest.
 */
WoikosEcosystem.prototype.Kill = function(herd, prey, preyPosition)
{
	const predator = WoikosData("ecosystem").Animals[herd.species].Predator;
	herd.prey = INVALID_ENTITY;
	this.CountEvent("killed", Engine.QueryInterface(prey, IID_WoikosAnimal).GetSpecies());
	Engine.QueryInterface(prey, IID_Health).Kill();

	const appetite = predator.FoodPerYear * herd.members.length - herd.eaten;
	if (appetite <= 0)
		return;
	for (const remains of WoikosEntitiesAround(preyPosition, 3, this.AllOwners(), IID_ResourceSupply))
	{
		const cmpSupply = Engine.QueryInterface(remains, IID_ResourceSupply);
		if (cmpSupply.GetType().generic != "food" || Engine.QueryInterface(remains, IID_WoikosAnimal))
			continue;
		herd.eaten += cmpSupply.TakeResources(Math.min(appetite, cmpSupply.GetCurrentAmount())).amount;
		return;
	}
};

/**
 * @return {Object} - Counts of plants by species and stage, and of animals by
 * species and owner, for the GUI and the tools.
 */
WoikosEcosystem.prototype.GetCensus = function()
{
	const census = {
		"plants": {},
		"animals": {},
		"capacity": this.capacity,
		"herds": Object.keys(this.herds).length,
		"lastYear": this.lastEvents
	};
	for (const bucket of this.plants)
		for (const key in bucket)
		{
			const cmpPlant = Engine.QueryInterface(+key, IID_WoikosPlant);
			const name = cmpPlant.GetSpecies() + "/" + cmpPlant.GetStage();
			census.plants[name] = (census.plants[name] || 0) + 1;
		}
	census.animals = this.CountAnimals();
	return census;
};

/**
 * @return {Object} - Number of animals by species.
 */
WoikosEcosystem.prototype.CountAnimals = function()
{
	const counts = {};
	for (const bucket of this.animals)
		for (const key in bucket)
		{
			const species = Engine.QueryInterface(+key, IID_WoikosAnimal).GetSpecies();
			counts[species] = (counts[species] || 0) + 1;
		}
	return counts;
};

Engine.RegisterSystemComponentType(IID_WoikosEcosystem, "WoikosEcosystem", WoikosEcosystem);
