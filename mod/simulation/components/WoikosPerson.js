/**
 * A person: name, sex, age, mother, experience per activity and combat role.
 *
 * Sex, life stage and role are template layers: the entity's template is
 * "woikos/role_<role>|woikos/sex_<sex>|woikos/stage_<stage>|<Base>" (no role
 * layer for children), so growing up or taking another weapon replaces the
 * entity, and this component hands its state over to the new one.
 *
 * The person's village (WoikosVillage on the owner's player entity) settles
 * ageing, births and deaths once a year.
 */
function WoikosPerson() {}

WoikosPerson.prototype.Schema =
	"<a:help>A person of Woikos. Rules: simulation/data/woikos/demography.json and skills.json.</a:help>" +
	"<a:example><Base>units/lbk/person</Base><Sex>female</Sex><Stage>adult</Stage><Role>bow</Role></a:example>" +
	"<element name='Base' a:help='Template of the culture this person belongs to, without the sex, stage and role layers.'><text/></element>" +
	"<element name='Sex'><choice><value>female</value><value>male</value></choice></element>" +
	"<element name='Stage'><choice><value>child</value><value>adolescent</value><value>adult</value><value>elder</value></choice></element>" +
	"<optional><element name='Role' a:help='Key in combat.json Roles.'><text/></element></optional>";

/**
 * Template name of a person.
 */
function WoikosPersonTemplate(base, sex, stage, role)
{
	const layers = [];
	if (stage != "child")
		layers.push("woikos/role_" + (role || "unarmed"));
	layers.push("woikos/sex_" + sex, "woikos/stage_" + stage, base);
	return layers.join("|");
}
Engine.RegisterGlobal("WoikosPersonTemplate", WoikosPersonTemplate);

/**
 * A new entity starts as an adult founder of its stage: an age within the
 * stage and some skill in every activity. Births (Setup) and renames
 * (TakeOver) overwrite this.
 */
WoikosPerson.prototype.Init = function()
{
	this.id = this.entity;
	this.name = WoikosRandomName(this.template.Sex);
	this.mother = undefined;
	this.birth = this.GetYearNow() - this.DrawFounderAge();
	this.skills = {};
	const founderSkill = WoikosData("demography").FounderSkill;
	for (const activity in WoikosData("skills").Activities)
		this.skills[activity] = this.template.Stage == "child" ? 0 : randFloat(founderSkill.Min, founderSkill.Max);
	this.deathAge = undefined;
	this.warnedOld = false;
	this.teaching = 1;
	this.appliedOutput = {};
};

/**
 * Founders placed by the map get their modifiers once every component exists.
 */
WoikosPerson.prototype.OnGlobalInitGame = function()
{
	this.ApplyModifiers();
};

WoikosPerson.prototype.DrawFounderAge = function()
{
	const stages = WoikosData("demography").Stages;
	const order = ["child", "adolescent", "adult", "elder"];
	const index = order.indexOf(this.template.Stage);
	const min = stages[order[index]].MinAge;
	const max = index + 1 < order.length ? stages[order[index + 1]].MinAge : min + 10;
	return randFloat(min, Math.min(max, min + 14));
};

WoikosPerson.prototype.GetYearNow = function()
{
	return Engine.QueryInterface(SYSTEM_ENTITY, IID_WoikosCalendar).GetYear();
};

/**
 * Sets up a newborn or a founder.
 * @param {Object} data - Any of "birth" (game year), "age", "mother" (name), "skills".
 */
WoikosPerson.prototype.Setup = function(data)
{
	if (data.birth !== undefined)
		this.birth = data.birth;
	if (data.age !== undefined)
		this.birth = this.GetYearNow() - data.age;
	if (data.mother !== undefined)
		this.mother = data.mother;
	if (data.skills)
		for (const activity in this.skills)
			this.skills[activity] = data.skills[activity] ?? 0;
	this.ApplyModifiers();
};

WoikosPerson.prototype.OnEntityRenamed = function(msg)
{
	this.renamed = true;
	Engine.QueryInterface(msg.newentity, IID_WoikosPerson)?.TakeOver(this);
};

/**
 * The village settles natural deaths itself; any other death is a killing.
 */
WoikosPerson.prototype.MarkNaturalDeath = function()
{
	this.naturalDeath = true;
};

/**
 * Tells the village when one of its people is killed or seized; a person
 * seized by raiders joins their village.
 */
WoikosPerson.prototype.OnOwnershipChanged = function(msg)
{
	if (!(msg.from > 0))
		return;
	const parameters = { "name": this.name };
	if (msg.to == INVALID_PLAYER)
	{
		if (!this.renamed && !this.naturalDeath)
			QueryPlayerIDInterface(msg.from, IID_WoikosVillage)?.CountEvent("killed");
		return;
	}
	if (msg.to <= 0)
		return;
	QueryPlayerIDInterface(msg.from, IID_WoikosVillage)?.CountEvent("seized");
	WoikosNotify([msg.from], "%(name)s has been carried off by raiders.", parameters);
	WoikosNotify([msg.to], "%(name)s has been brought back to the village as a captive.", parameters);
};

/**
 * Inherits the state of the person this entity replaces.
 */
WoikosPerson.prototype.TakeOver = function(previous)
{
	for (const key of ["id", "name", "mother", "birth", "deathAge", "warnedOld", "teaching"])
		this[key] = previous[key];
	this.skills = clone(previous.skills);
	this.appliedOutput = {};
	this.ApplyModifiers();
	// 0 A.D. keeps the stance through a template change; a new weapon comes
	// with its own (armed people defend themselves, the unarmed flee).
	if (previous.GetRole() != this.GetRole())
	{
		const cmpUnitAI = Engine.QueryInterface(this.entity, IID_UnitAI);
		cmpUnitAI?.SwitchToStance(cmpUnitAI.template.DefaultStance);
	}
};

WoikosPerson.prototype.GetId = function() { return this.id; };
WoikosPerson.prototype.GetName = function() { return this.name; };
WoikosPerson.prototype.SetName = function(name) { this.name = name; };
WoikosPerson.prototype.GetMother = function() { return this.mother; };
WoikosPerson.prototype.GetBase = function() { return this.template.Base; };
WoikosPerson.prototype.GetSex = function() { return this.template.Sex; };
WoikosPerson.prototype.GetStage = function() { return this.template.Stage; };
WoikosPerson.prototype.GetRole = function() { return this.template.Role || "unarmed"; };
WoikosPerson.prototype.GetSkills = function() { return this.skills; };
WoikosPerson.prototype.GetAge = function() { return this.GetYearNow() - this.birth; };

WoikosPerson.prototype.GetFoodPerYear = function()
{
	return WoikosData("demography").Stages[this.template.Stage].FoodPerYear;
};

/**
 * @return {string} - The stage this person's age calls for.
 */
WoikosPerson.prototype.GetStageForAge = function()
{
	const age = this.GetAge();
	let stage = "child";
	const stages = WoikosData("demography").Stages;
	for (const name in stages)
		if (age >= stages[name].MinAge)
			stage = name;
	return stage;
};

/**
 * Old age: an elder's age at death is drawn when first settled as an elder,
 * and announced a few years before.
 * @return {string|undefined} - "dies", "warning" (first time only) or undefined.
 */
WoikosPerson.prototype.SettleOldAge = function(oldAge)
{
	if (this.template.Stage != "elder")
		return undefined;
	const age = this.GetAge();
	if (this.deathAge === undefined)
		this.deathAge = age + randFloat(oldAge.MinYearsAsElder, oldAge.MaxYearsAsElder);
	if (age >= this.deathAge)
		return "dies";
	if (this.warnedOld || age < this.deathAge - oldAge.WarningYears)
		return undefined;
	this.warnedOld = true;
	return "warning";
};

/**
 * Replaces this person's entity by the template of another stage or role.
 * @return {number} - The new entity.
 */
WoikosPerson.prototype.Become = function(stage, role)
{
	const template = WoikosPersonTemplate(this.template.Base, this.template.Sex, stage, role);
	return ChangeEntityTemplate(this.entity, template);
};

WoikosPerson.prototype.CanTakeRole = function(role)
{
	return this.template.Stage != "child" && role in WoikosData("combat").Roles && role != this.GetRole();
};

/**
 * Output multiplier of a skill level.
 */
WoikosPerson.prototype.GetOutput = function(skill, data)
{
	return data.MinOutput + (data.MaxOutput - data.MinOutput) * skill;
};

/**
 * Records time spent on an activity: the person learns, and the village's
 * tools wear.
 */
WoikosPerson.prototype.RecordWork = function(activity, seconds)
{
	const data = WoikosData("skills");
	if (!(activity in this.skills))
		return;
	const learning = data.AgeLearningFactor[this.template.Stage] * this.teaching;
	const skill = this.skills[activity];
	this.skills[activity] = Math.min(1, skill + (1 - skill) * learning * seconds / data.LearningTime);

	const output = this.GetOutput(this.skills[activity], data);
	if (Math.abs(output - (this.appliedOutput[activity] ?? 0)) >= data.UpdateThreshold)
		this.ApplyModifiers();

	QueryOwnerInterface(this.entity, IID_WoikosVillage)?.WearTools(activity, seconds);
};

/**
 * Turns skills, sex and role into modifiers of this entity's gather rates,
 * build rate, damage and health.
 */
WoikosPerson.prototype.ApplyModifiers = function()
{
	const skills = WoikosData("skills");
	const combat = WoikosData("combat");
	const modifiers = {};
	const multiply = (property, value) => {
		modifiers[property] = [{ "multiply": value }];
	};

	for (const activity in this.skills)
		this.appliedOutput[activity] = this.GetOutput(this.skills[activity], skills);
	for (const type in skills.ResourceActivity)
		multiply("ResourceGatherer/Rates/" + type, this.appliedOutput[skills.ResourceActivity[type]]);
	multiply("Builder/Rate", this.appliedOutput.build);

	const role = combat.Roles[this.GetRole()];
	const fighting = (role.Skill ? this.GetOutput(this.skills[role.Skill], combat) : 1) * combat.SexDamage[this.template.Sex];
	for (const attack of ["Melee", "Ranged"])
		for (const damage of ["Hack", "Pierce", "Crush"])
			multiply("Attack/" + attack + "/Damage/" + damage, fighting);
	multiply("Health/Max", combat.SexHealth[this.template.Sex]);

	const cmpModifiersManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_ModifiersManager);
	cmpModifiersManager.RemoveAllModifiers("woikos/person", this.entity);
	cmpModifiersManager.AddModifiers("woikos/person", modifiers, this.entity);
};

/**
 * Elders working near a person speed up its learning; settled once a year.
 */
WoikosPerson.prototype.UpdateTeaching = function()
{
	const teaching = WoikosData("skills").ElderTeaching;
	const position = WoikosPosition(this.entity);
	const owner = Engine.QueryInterface(this.entity, IID_Ownership).GetOwner();
	this.teaching = 1;
	if (!position || this.template.Stage == "elder")
		return;
	for (const other of WoikosEntitiesAround(position, teaching.Range, [owner], IID_WoikosPerson))
		if (Engine.QueryInterface(other, IID_WoikosPerson).GetStage() == "elder")
		{
			this.teaching = teaching.Factor;
			return;
		}
};

/**
 * @return {Object} - What the GUI shows about this person.
 */
WoikosPerson.prototype.GetState = function()
{
	const activities = WoikosData("skills").Activities;
	const skills = {};
	for (const activity in this.skills)
		skills[activity] = { "name": activities[activity].Name, "level": this.skills[activity] };
	return {
		"name": this.name,
		"sex": this.template.Sex,
		"stage": this.template.Stage,
		"age": Math.floor(this.GetAge()),
		"mother": this.mother,
		"role": this.GetRole(),
		"skills": skills,
		"old": this.warnedOld
	};
};

Engine.RegisterComponentType(IID_WoikosPerson, "WoikosPerson", WoikosPerson);
