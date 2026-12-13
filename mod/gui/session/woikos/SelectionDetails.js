/**
 * Adds who a person is (name, age, mother, experience) and the state of
 * houses, fields and plants to 0 A.D.'s single-selection details.
 */
{
	const woikosBaseDisplaySingle = displaySingle;

	displaySingle = function(entState)
	{
		woikosBaseDisplaySingle(entState);
		if (!entState.woikos)
			return;
		const woikos = entState.woikos;
		if (woikos.person)
			g_WoikosShowPerson(woikos.person);
		else if (woikos.house)
			g_WoikosSetSecondary(sprintf(translate("Room for %(room)s, %(water)s, %(age)s of %(lifespan)s years%(rotten)s"), {
				"room": woikos.house.room,
				"water": woikos.house.water ? translate("water near") : translate("no water"),
				"age": woikos.house.age,
				"lifespan": woikos.house.lifespan,
				"rotten": woikos.house.rotten ? translate(", rotten") : ""
			}));
		else if (woikos.band)
			g_WoikosSetSecondary(sprintf(translate("%(people)s people — %(mood)s"), {
				"people": woikos.band.people,
				"mood": woikos.band.mood ? translate(g_WoikosMoodNames[woikos.band.mood]) : ""
			}));
		else if (woikos.field)
			g_WoikosSetSecondary(sprintf(translate("Fertility %(fertility)s%%, yield %(yield)s%%"), {
				"fertility": Math.round(100 * woikos.field.fertility),
				"yield": Math.round(100 * woikos.field.yield)
			}));
	};
}

const g_WoikosMoodNames = {
	"hostile": markForTranslation("hostile to your village"),
	"wary": markForTranslation("wary of your village"),
	"friendly": markForTranslation("friendly to your village")
};

const g_WoikosStageNames = {
	"female": {
		"child": markForTranslation("Girl"),
		"adolescent": markForTranslation("Young woman"),
		"adult": markForTranslation("Woman"),
		"elder": markForTranslation("Old woman")
	},
	"male": {
		"child": markForTranslation("Boy"),
		"adolescent": markForTranslation("Young man"),
		"adult": markForTranslation("Man"),
		"elder": markForTranslation("Old man")
	}
};

function g_WoikosSetSecondary(text)
{
	const primary = Engine.GetGUIObjectByName("primary");
	const secondary = Engine.GetGUIObjectByName("secondary");
	primary.size.rbottom = 50;
	secondary.caption = text;
	secondary.hidden = false;
}

function g_WoikosShowPerson(person)
{
	Engine.GetGUIObjectByName("primary").caption = person.name;
	let description = sprintf(translate("%(stage)s, %(age)s"), {
		"stage": translate(g_WoikosStageNames[person.sex][person.stage]),
		"age": person.age
	});
	if (person.mother)
		description += sprintf(translate(", child of %(mother)s"), { "mother": person.mother });
	if (person.old)
		description += translate(" — getting old");
	g_WoikosSetSecondary(description);

	// The experience icon shows the best skill; its tooltip lists them all.
	const skills = Object.values(person.skills).sort((a, b) => b.level - a.level);
	const experience = Engine.GetGUIObjectByName("experience");
	if (!skills.length || person.stage == "child")
	{
		experience.hidden = true;
		return;
	}
	experience.hidden = false;
	Engine.GetGUIObjectByName("experienceBar").size.rtop = 100 - 100 * skills[0].level;
	experience.tooltip = setStringTags(translate("Experience"), g_TooltipTextFormats.namePrimaryBig) + "\n" +
		skills.map(skill => sprintf(translate("%(activity)s: %(level)s%%"), {
			"activity": translate(skill.name),
			"level": Math.round(100 * skill.level)
		})).join("\n");
}
