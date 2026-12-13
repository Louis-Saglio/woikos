/**
 * Woikos autopilot: a scripted player that runs a village the plain way, so
 * that the demography and the economy can be measured and tuned without a
 * human. It is tooling, not the game's AI: it reads the simulation directly
 * and gives orders through ProcessCommand like a player would.
 *
 * Every few seconds, for each player it runs:
 *   1. decide what to build: a longhouse when the village runs short of room
 *      (or the founders' camp gets old), a field when farmers lack fields;
 *   2. decide how many people each job needs: builders, farmers, then the
 *      materials of the next longhouse and of repairs, then food or timber;
 *   3. keep people on their job, move the fewest people possible, and give
 *      orders only to people whose job changed or who stand idle;
 *   4. deal with the nearest hunter-gatherer band that is not hostile: an
 *      envoy stays at its camp to buy flint when stone runs short and to
 *      ask for a bride when the village has few women of child-bearing age.
 *
 * State lives in plain objects on the Trigger component (serialisable).
 * Settings: simulation/data/woikos_autopilot.json (written by tools/run.py).
 */

const WOIKOS_AUTOPILOT = {
	"longhouse": "structures/lbk/longhouse",
	"field": "structures/lbk/field",
	"camp": "structures/lbk/camp",
	// Build a longhouse when free room falls below this, or a house nears its rot.
	"minFreeRoom": 6,
	"rotWarningYears": 5,
	// A work camp goes up next to a resource this far from every dropsite.
	"campDistance": 70,
	"farmersPerField": 4,
	"buildersPerFoundation": 4,
	"buildersPerRepair": 2,
	// Gather rate of a farmer, food per second, before skill and fertility,
	// and the share of it that reaches the stores (walking, carrying).
	"farmRate": 4.5,
	"farmDelivered": 0.7,
	// Farmers aim at a multiple of what the village eats, set by the years of
	// food in store: [years in store, multiple], first match.
	"foodMargins": [[0.5, 1.3], [1, 1.1], [2, 0.9], [Infinity, 0.6]],
	// Stone kept for tools: at least minStone, stonePerWorker per worker.
	"minStone": 60,
	"stonePerWorker": 3,
	// Most people sent to one material at once: at least minPerMaterial, more
	// in a large village (one per workersPerMaterial workers).
	"minPerMaterial": 3,
	"workersPerMaterial": 8,
	"searchRange": 450,
	"livestockRange": 30,
	// Hunter-gatherers: a bride is asked for while fewer than this share of
	// the village are women of child-bearing age (and fewer than minWomen);
	// flint is bought while the stores hold a year of food beyond the price.
	"brideShare": 0.15,
	"minWomen": 3,
	"tradesPerUpdate": 2,
	"bandRange": 1500,
	// Reserve kept for the next fields, on top of the longhouse cost.
	"woodReserve": 60
};

Trigger.prototype.WoikosAutopilotInit = function(settings)
{
	this.woikosAutopilot = {};
	for (const player of settings.players)
		this.woikosAutopilot[player] = { "jobs": {}, "home": undefined, "ticks": 0, "trades": 0, "brides": 0 };
};

Trigger.prototype.WoikosAutopilotUpdate = function()
{
	for (const player in this.woikosAutopilot)
		if (QueryPlayerIDInterface(+player)?.IsActive())
			this.WoikosAutopilotPlay(+player, this.woikosAutopilot[player]);
};

Trigger.prototype.WoikosAutopilotPlay = function(player, state)
{
	++state.ticks;
	const village = this.WoikosAutopilotSurvey(player, state);
	if (!village.home)
		return;

	this.WoikosAutopilotBuild(player, village);
	const wanted = this.WoikosAutopilotWantedJobs(village);
	this.WoikosAutopilotAssign(player, state, village, wanted);
	this.WoikosAutopilotDeal(player, state, village);
	if (state.ticks % 10 == 0)
		this.WoikosAutopilotLog(player, state, village, wanted);
	if (state.ticks % 5 == 0)
		this.WoikosAutopilotHerd(player, village);
};

/**
 * Everything the autopilot looks at, gathered once per update.
 */
Trigger.prototype.WoikosAutopilotSurvey = function(player, state)
{
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const village = {
		"player": player,
		"workers": [],
		"homes": [],
		"longhouses": [],
		"fields": [],
		"foundations": [],
		"damaged": [],
		"ageing": 0,
		"dropsites": [],
		"livestock": [],
		"resources": QueryPlayerIDInterface(player).GetResourceCounts(),
		"state": QueryPlayerIDInterface(player, IID_WoikosVillage).GetState()
	};
	for (const entity of cmpRangeManager.GetEntitiesByPlayer(player))
	{
		const cmpPerson = Engine.QueryInterface(entity, IID_WoikosPerson);
		if (cmpPerson)
		{
			if (cmpPerson.GetStage() != "child" && WoikosPosition(entity))
				village.workers.push(entity);
			continue;
		}
		if (Engine.QueryInterface(entity, IID_Foundation))
		{
			village.foundations.push(entity);
			continue;
		}
		const cmpAnimal = Engine.QueryInterface(entity, IID_WoikosAnimal);
		if (cmpAnimal)
		{
			village.livestock.push(entity);
			continue;
		}
		if (Engine.QueryInterface(entity, IID_WoikosField))
			village.fields.push(entity);
		if (Engine.QueryInterface(entity, IID_ResourceDropsite))
			village.dropsites.push(entity);
		const cmpHouse = Engine.QueryInterface(entity, IID_WoikosHouse);
		if (cmpHouse && cmpHouse.GetState().room > 0)
		{
			village.homes.push(entity);
			if (Engine.QueryInterface(entity, IID_Identity).HasClass("Longhouse"))
				village.longhouses.push(entity);
			// Longhouses are worth repairing; the founders' camp is left to rot.
			const cmpHealth = Engine.QueryInterface(entity, IID_Health);
			if (Engine.QueryInterface(entity, IID_Identity).HasClass("Longhouse") &&
				cmpHealth && cmpHealth.GetHitpoints() < 0.75 * cmpHealth.GetMaxHitpoints())
				village.damaged.push(entity);
			const house = cmpHouse.GetState();
			if (house.age > house.lifespan - WOIKOS_AUTOPILOT.rotWarningYears)
				village.ageing += house.room;
		}
	}
	if (!state.home && village.homes.length)
		state.home = WoikosPosition(village.homes[0]);
	village.home = state.home;
	village.band = village.home && this.WoikosAutopilotFindBand(player, village.home);
	return village;
};

Trigger.prototype.WoikosAutopilotIsBuilding = function(village, template)
{
	return village.foundations.some(entity => entity == INVALID_ENTITY ||
		Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager).GetCurrentTemplateName(entity) == "foundation|" + template);
};

Trigger.prototype.WoikosAutopilotCanAfford = function(village, template, reserve = {})
{
	const costs = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager).GetTemplate(template).Cost.Resources;
	return Object.keys(costs).every(type => village.resources[type] >= +costs[type] + (reserve[type] ?? 0));
};

/**
 * Farmers the village needs to feed itself, times a margin that falls as the
 * stores fill; the expected output of a farmer follows the fields' current
 * yield (fertility, climate).
 */
Trigger.prototype.WoikosAutopilotFarmersNeeded = function(village)
{
	const need = village.state.foodNeed;
	if (!need)
		return 0;
	const yearLength = WoikosData("calendar").YearLength / 1000;
	let yieldFactor = 1;
	if (village.fields.length)
		yieldFactor = village.fields.reduce((sum, field) =>
			sum + Engine.QueryInterface(field, IID_WoikosField).GetYieldFactor(), 0) / village.fields.length;
	const perFarmer = WOIKOS_AUTOPILOT.farmRate * yearLength * WOIKOS_AUTOPILOT.farmDelivered * Math.max(0.2, yieldFactor);
	const stockYears = village.resources.food / need;
	const margin = WOIKOS_AUTOPILOT.foodMargins.find(([years]) => stockYears < years)[1];
	return Math.ceil(margin * need / perFarmer);
};

Trigger.prototype.WoikosAutopilotBuild = function(player, village)
{
	const state = village.state;
	const campOnly = !village.longhouses.length;
	const needRoom = state.room - village.ageing - state.population < WOIKOS_AUTOPILOT.minFreeRoom || campOnly;
	if (needRoom && !this.WoikosAutopilotIsBuilding(village, WOIKOS_AUTOPILOT.longhouse) &&
		this.WoikosAutopilotCanAfford(village, WOIKOS_AUTOPILOT.longhouse))
		this.WoikosAutopilotConstruct(player, village, WOIKOS_AUTOPILOT.longhouse, 25, 160, [-Math.PI / 4, Math.PI * 3 / 4]);

	const farmers = Math.min(this.WoikosAutopilotFarmersNeeded(village), village.workers.length);
	if (village.fields.length * WOIKOS_AUTOPILOT.farmersPerField < farmers &&
		!this.WoikosAutopilotIsBuilding(village, WOIKOS_AUTOPILOT.field) &&
		this.WoikosAutopilotCanAfford(village, WOIKOS_AUTOPILOT.field))
		this.WoikosAutopilotConstruct(player, village, WOIKOS_AUTOPILOT.field, 20, 160, [0, Math.PI / 4]);
};

/**
 * Places a foundation at the first free spot on rings around the village.
 */
Trigger.prototype.WoikosAutopilotConstruct = function(player, village, template, minRange, maxRange, angles)
{
	const spot = this.WoikosAutopilotFindSpot(player, template, village.home, minRange, maxRange, angles);
	if (!spot || !village.workers.length)
		return;
	// A foundation needs someone to start it; the job assignment adds more builders.
	ProcessCommand(player, {
		"type": "construct",
		"template": template,
		"x": spot.x,
		"z": spot.z,
		"angle": spot.angle,
		"actorSeed": 0,
		"entities": [village.workers[0]],
		"autorepair": true,
		"autocontinue": true,
		"queued": false
	});
};

/**
 * @param {boolean} required - Whether failing to find a spot is worth a
 *   warning (a work camp near a resource in unexplored land is not: the
 *   gatherer explores it on the way and the next order places the camp).
 */
Trigger.prototype.WoikosAutopilotFindSpot = function(player, template, centre, minRange, maxRange, angles, required = true)
{
	const preview = Engine.AddLocalEntity("preview|" + template);
	const cmpPosition = Engine.QueryInterface(preview, IID_Position);
	Engine.QueryInterface(preview, IID_Ownership).SetOwner(player);
	const cmpBuildRestrictions = Engine.QueryInterface(preview, IID_BuildRestrictions);
	let spot;
	const failures = {};
	for (let range = minRange; range <= maxRange && !spot; range += 8)
	{
		const steps = Math.max(8, Math.round(2 * Math.PI * range / 12));
		const offset = randFloat(0, 2 * Math.PI);
		for (let i = 0; i < steps && !spot; ++i)
		{
			const direction = offset + 2 * Math.PI * i / steps;
			const x = centre.x + range * Math.cos(direction);
			const z = centre.y + range * Math.sin(direction);
			for (const angle of angles)
			{
				cmpPosition.JumpTo(x, z);
				cmpPosition.SetYRotation(angle);
				const result = cmpBuildRestrictions.CheckPlacement();
				if (result.success)
				{
					spot = { "x": x, "z": z, "angle": angle };
					break;
				}
				failures[result.message] = (failures[result.message] ?? 0) + 1;
			}
		}
	}
	Engine.DestroyEntity(preview);
	if (!spot && required)
		warn("Autopilot: no room for " + template + " (" + uneval(failures) + ")");
	return spot;
};

/**
 * How many people each job needs, in order of priority:
 *   1. farmers enough to eat (more while the stores are low);
 *   2. builders on foundations, then on the one damaged longhouse whose
 *      repair the stores can pay for (a repair without materials waits);
 *   3. materials towards stock targets: the next longhouse plus the repairs
 *      to come, wood for fields, stone for tools; the most lacking first;
 *   4. whoever is left gathers food or stockpiles timber.
 * @return {Object[]} - [{ "job": string, "count": number }].
 */
Trigger.prototype.WoikosAutopilotWantedJobs = function(village)
{
	const wanted = [];
	const need = village.state.foodNeed;
	const food = village.resources.food;
	const fieldSlots = village.fields.length * WOIKOS_AUTOPILOT.farmersPerField;
	wanted.push({ "job": "farm", "count": Math.min(fieldSlots, this.WoikosAutopilotFarmersNeeded(village)) });
	if (village.band !== undefined && (this.WoikosAutopilotWantsFlint(village) || this.WoikosAutopilotWantsBride(village)))
		wanted.push({ "job": "band:" + village.band, "count": 1 });

	for (const foundation of village.foundations)
		wanted.push({ "job": "build:" + foundation, "count": WOIKOS_AUTOPILOT.buildersPerFoundation });
	const repair = this.WoikosAutopilotRepairToDo(village);
	if (repair !== undefined)
		wanted.push({ "job": "build:" + repair, "count": WOIKOS_AUTOPILOT.buildersPerRepair });

	const targets = this.WoikosAutopilotStockTargets(village);
	const lacking = Object.keys(targets)
		.map(type => ({ "type": type, "share": Math.max(0, 1 - village.resources[type] / targets[type]) }))
		.filter(entry => entry.share > 0)
		.sort((a, b) => b.share - a.share);
	const perMaterial = Math.max(WOIKOS_AUTOPILOT.minPerMaterial,
		Math.round(village.workers.length / WOIKOS_AUTOPILOT.workersPerMaterial));
	for (const entry of lacking)
		wanted.push({ "job": entry.type, "count": Math.max(1, Math.round(perMaterial * entry.share)) });

	wanted.push({ "job": food < need ? "food" : "timber", "count": Infinity });
	return wanted;
};

/**
 * The most damaged longhouse whose repair the stores can pay for, if any.
 */
Trigger.prototype.WoikosAutopilotRepairToDo = function(village)
{
	const repairShare = WoikosData("buildings").RepairCostShare;
	let best;
	let bestDamage = 0;
	for (const house of village.damaged)
	{
		const cmpHealth = Engine.QueryInterface(house, IID_Health);
		const damage = 1 - cmpHealth.GetHitpoints() / cmpHealth.GetMaxHitpoints();
		const costs = Engine.QueryInterface(house, IID_Cost).GetResourceCosts();
		const affordable = Object.keys(costs).every(type =>
			village.resources[type] >= costs[type] * repairShare * damage);
		if (affordable && damage > bestDamage)
		{
			best = house;
			bestDamage = damage;
		}
	}
	return best;
};

/**
 * Stock of each material the village wants on hand: the next longhouse,
 * repairs of the houses that will rot within a few years, fields, tools.
 */
Trigger.prototype.WoikosAutopilotStockTargets = function(village)
{
	const templates = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
	const houseCost = templates.GetTemplate(WOIKOS_AUTOPILOT.longhouse).Cost.Resources;
	const repairShare = WoikosData("buildings").RepairCostShare;
	const repairs = village.longhouses.filter(house => {
		const state = Engine.QueryInterface(house, IID_WoikosHouse).GetState();
		return state.age > state.lifespan - WOIKOS_AUTOPILOT.rotWarningYears;
	}).length;
	const targets = {};
	for (const type of ["timber", "clay", "wood"])
		targets[type] = +(houseCost[type] ?? 0) * (1 + repairs * repairShare);
	targets.wood += WOIKOS_AUTOPILOT.woodReserve;
	targets.stone = Math.max(WOIKOS_AUTOPILOT.minStone, WOIKOS_AUTOPILOT.stonePerWorker * village.workers.length);
	return targets;
};

/**
 * Keeps people on their jobs where they are still needed, moves the rest
 * to the unmet jobs in order of priority, and gives the orders.
 */
Trigger.prototype.WoikosAutopilotAssign = function(player, state, village, wanted)
{
	const jobs = {};
	for (const worker of village.workers)
		if (state.jobs[worker])
			jobs[worker] = state.jobs[worker];
	state.jobs = jobs;

	const counts = {};
	const unassigned = [];
	const limit = {};
	for (const entry of wanted)
		limit[entry.job] = entry.count;
	for (const worker of village.workers)
	{
		const job = jobs[worker];
		if (job && (counts[job] ?? 0) < (limit[job] ?? 0))
			counts[job] = (counts[job] ?? 0) + 1;
		else
		{
			delete jobs[worker];
			unassigned.push(worker);
		}
	}
	// The highest-priority unmet job takes people from the lowest-priority jobs.
	for (const entry of wanted)
	{
		while ((counts[entry.job] ?? 0) < entry.count)
		{
			let worker = unassigned.pop();
			if (worker === undefined)
				worker = this.WoikosAutopilotTakeFrom(jobs, counts, wanted, entry.job);
			if (worker === undefined)
				break;
			jobs[worker] = entry.job;
			counts[entry.job] = (counts[entry.job] ?? 0) + 1;
			this.WoikosAutopilotOrder(player, village, worker, entry.job);
		}
	}
	for (const worker of village.workers)
		if (jobs[worker] && Engine.QueryInterface(worker, IID_UnitAI)?.IsIdle())
			this.WoikosAutopilotOrder(player, village, worker, jobs[worker]);
};

Trigger.prototype.WoikosAutopilotTakeFrom = function(jobs, counts, wanted, forJob)
{
	const index = wanted.findIndex(entry => entry.job == forJob);
	for (let i = wanted.length - 1; i > index; --i)
	{
		const job = wanted[i].job;
		if (job == forJob)
			continue;
		const worker = Object.keys(jobs).find(entity => jobs[entity] == job);
		if (worker !== undefined)
		{
			--counts[job];
			delete jobs[worker];
			return +worker;
		}
	}
	return undefined;
};

Trigger.prototype.WoikosAutopilotOrder = function(player, village, worker, job)
{
	if (job.startsWith("build:"))
	{
		ProcessCommand(player, { "type": "repair", "entities": [worker], "target": +job.slice(6), "autocontinue": true, "queued": false });
		return;
	}
	if (job.startsWith("band:"))
	{
		const camp = WoikosPosition(+job.slice(5));
		const spot = camp && WoikosRandomPointAround(camp, 10, 20);
		if (spot)
			ProcessCommand(player, { "type": "walk", "entities": [worker], "x": spot.x, "z": spot.y, "queued": false });
		return;
	}
	const types = {
		"farm": ["food.grain"],
		"food": ["food.fruit"],
		"timber": ["timber.tree"],
		"wood": ["wood.tree"],
		"clay": ["clay.pit"],
		"stone": ["stone.rock"]
	}[job];
	const target = this.WoikosAutopilotFindResource(player, village, types);
	if (target === undefined)
		return;
	ProcessCommand(player, { "type": "gather", "entities": [worker], "target": target, "queued": false });
	if (job == "timber" || job == "clay" || job == "stone")
		this.WoikosAutopilotCampNear(player, village, target);
};

/**
 * Puts up a work camp next to a resource far from every dropsite.
 */
Trigger.prototype.WoikosAutopilotCampNear = function(player, village, target)
{
	const position = WoikosPosition(target);
	if (!position || this.WoikosAutopilotIsBuilding(village, WOIKOS_AUTOPILOT.camp) ||
		!this.WoikosAutopilotCanAfford(village, WOIKOS_AUTOPILOT.camp) ||
		village.dropsites.some(dropsite => WoikosPosition(dropsite)?.distanceTo(position) < WOIKOS_AUTOPILOT.campDistance))
		return;
	const spot = this.WoikosAutopilotFindSpot(player, WOIKOS_AUTOPILOT.camp, position, 8, 40, [0], false);
	if (!spot)
		return;
	ProcessCommand(player, {
		"type": "construct",
		"template": WOIKOS_AUTOPILOT.camp,
		"x": spot.x,
		"z": spot.z,
		"angle": spot.angle,
		"actorSeed": 0,
		"entities": [village.workers[0]],
		"autorepair": true,
		"autocontinue": true,
		"queued": false
	});
	// Count it at once, so that the next orders of this update do not place another.
	village.foundations.push(INVALID_ENTITY);
};

/**
 * The resource of one of the types nearest to the village that still has
 * room for a gatherer: woodcutters thus clear the land around the village.
 */
Trigger.prototype.WoikosAutopilotFindResource = function(player, village, types)
{
	const candidates = WoikosEntitiesAround(village.home, WOIKOS_AUTOPILOT.searchRange, [0, player], IID_ResourceSupply);
	for (const entity of candidates)
	{
		const cmpSupply = Engine.QueryInterface(entity, IID_ResourceSupply);
		const type = cmpSupply.GetType();
		if (types.indexOf(type.generic + "." + type.specific) == -1 || cmpSupply.GetCurrentAmount() <= 0 ||
			cmpSupply.GetNumGatherers() >= cmpSupply.GetMaxGatherers() || Engine.QueryInterface(entity, IID_Foundation))
			continue;
		return entity;
	}
	return undefined;
};

/**
 * The nearest hunter-gatherer camp within reach that is not hostile.
 */
Trigger.prototype.WoikosAutopilotFindBand = function(player, home)
{
	let best;
	let bestDistance = WOIKOS_AUTOPILOT.bandRange;
	for (const camp of Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosEcosystem).GetBands())
	{
		const position = WoikosPosition(camp);
		const distance = position && position.distanceTo(home);
		if (distance < bestDistance && Engine.QueryInterface(camp, IID_WoikosBand).GetMood(player) != "hostile")
		{
			best = camp;
			bestDistance = distance;
		}
	}
	return best;
};

Trigger.prototype.WoikosAutopilotWantsFlint = function(village)
{
	return village.resources.stone < this.WoikosAutopilotStockTargets(village).stone &&
		village.resources.food >= village.state.foodNeed + this.WoikosAutopilotFlintPrice().food;
};

/**
 * Whether the village lacks women of child-bearing age and can pay the bride
 * gift with half a year of food left in store.
 */
Trigger.prototype.WoikosAutopilotWantsBride = function(village)
{
	const women = village.state.fertileWomen;
	const gift = WoikosData("foragers").Marriage.Give;
	const affordable = Object.keys(gift).every(type =>
		village.resources[type] >= gift[type] + (type == "food" ? village.state.foodNeed / 2 : 0));
	return affordable && (women < WOIKOS_AUTOPILOT.minWomen || women < WOIKOS_AUTOPILOT.brideShare * village.state.population);
};

/**
 * @return {Object} - What the band asks for its flint deal.
 */
Trigger.prototype.WoikosAutopilotFlintPrice = function()
{
	return this.WoikosAutopilotFlintDeal().deal.Give;
};

Trigger.prototype.WoikosAutopilotFlintDeal = function()
{
	const deals = WoikosData("foragers").Exchange.Deals;
	const index = deals.findIndex(deal => deal.Get.stone);
	return { "index": index, "deal": deals[index] };
};

/**
 * Once the envoy stands at the band's camp: buys flint and asks for brides.
 */
Trigger.prototype.WoikosAutopilotDeal = function(player, state, village)
{
	if (village.band === undefined)
		return;
	const cmpBand = Engine.QueryInterface(village.band, IID_WoikosBand);
	if (this.WoikosAutopilotWantsBride(village) && cmpBand.CheckMarriage(player) === undefined)
	{
		ProcessCommand(player, { "type": "woikos-band-marry", "band": village.band });
		++state.brides;
	}
	const flint = this.WoikosAutopilotFlintDeal();
	for (let i = 0; i < WOIKOS_AUTOPILOT.tradesPerUpdate; ++i)
	{
		village.resources = QueryPlayerIDInterface(player).GetResourceCounts();
		if (!this.WoikosAutopilotWantsFlint(village) || cmpBand.CheckExchange(player, flint.deal.Give) !== undefined)
			break;
		ProcessCommand(player, { "type": "woikos-band-trade", "band": village.band, "deal": flint.index });
		++state.trades;
	}
};

/**
 * One "[AUTOPILOT] {json}" line on stdout: what each job wants and has.
 */
Trigger.prototype.WoikosAutopilotLog = function(player, state, village, wanted)
{
	const have = {};
	for (const worker in state.jobs)
	{
		const job = state.jobs[worker].replace(/:.*/, "");
		have[job] = (have[job] ?? 0) + 1;
	}
	const idle = village.workers.filter(worker => Engine.QueryInterface(worker, IID_UnitAI)?.IsIdle()).length;
	print("[AUTOPILOT] " + JSON.stringify({
		"year": Math.floor(Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear()),
		"player": player,
		"workers": village.workers.length,
		"idle": idle,
		"have": have,
		"wanted": wanted.map(entry => entry.job.replace(/:.*/, "") + "=" + entry.count).join(" "),
		"fields": village.fields.length,
		"trades": state.trades,
		"brides": state.brides,
		"foundations": village.foundations.length
	}) + "\n");
};

/**
 * Livestock grazes next to the fields, so that it manures them.
 */
Trigger.prototype.WoikosAutopilotHerd = function(player, village)
{
	if (!village.fields.length)
		return;
	const field = WoikosPosition(village.fields[village.fields.length - 1]);
	const stray = village.livestock.filter(animal => {
		const position = WoikosPosition(animal);
		return position && !village.fields.some(other => WoikosPosition(other)?.distanceTo(position) < WOIKOS_AUTOPILOT.livestockRange);
	});
	if (stray.length)
		ProcessCommand(player, { "type": "walk", "entities": stray, "x": field.x, "z": field.y, "queued": false });
};

{
	const settings = Engine.ReadJSONFile("simulation/data/woikos_autopilot.json");
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	cmpTrigger.WoikosAutopilotInit(settings);
	cmpTrigger.DoRepeatedly(settings.interval, "WoikosAutopilotUpdate", {}, 1000);
}
