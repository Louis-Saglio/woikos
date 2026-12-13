/**
 * The village panel: year and climate, people by life stage, room in houses,
 * the year's food, stone tools.
 */
var g_WoikosVillagePanel = {
	"update": function()
	{
		const panel = Engine.GetGUIObjectByName("woikosVillagePanel");
		const player = g_ViewedPlayer > 0 ? g_ViewedPlayer : 1;
		const village = Engine.GuiInterfaceCall("WoikosGetVillageState", player);
		panel.hidden = !village;
		if (!village)
			return;

		const climate = Engine.GuiInterfaceCall("WoikosGetClimate");
		const stages = village.stages;
		const lines = [
			climate ?
				sprintf(translate("Year %(year)s — %(climate)s climate"), { "year": village.year + 1, "climate": translate(climate.name) }) :
				sprintf(translate("Year %(year)s"), { "year": village.year + 1 }),
			sprintf(translate("%(population)s people, room for %(room)s: %(children)s children, %(adolescents)s young, %(adults)s adults, %(elders)s old"), {
				"population": village.population,
				"room": village.room,
				"children": stages.child,
				"adolescents": stages.adolescent,
				"adults": stages.adult,
				"elders": stages.elder
			}),
			sprintf(translate("%(women)s women can bear children"), { "women": village.fertileWomen }),
			sprintf(translate("Food: %(need)s eaten a year; %(stock)s stored, %(storage)s kept from spoiling"), {
				"need": Math.round(village.foodNeed),
				"stock": Math.floor(village.food),
				"storage": village.storage
			})
		];
		if (village.lastYear)
		{
			const last = village.lastYear;
			lines.push(sprintf(translate("Last year: %(fed)s%% fed, %(births)s born, %(deaths)s died, %(spoiled)s food spoiled"), {
				"fed": Math.round(100 * last.foodRatio),
				"births": last.events.births,
				"deaths": last.events.deaths,
				"spoiled": Math.round(last.events.spoiled)
			}));
			if (last.events.killed || last.events.seized)
				lines.push(coloredText(sprintf(translate("Last year: %(killed)s killed, %(seized)s carried off"), {
					"killed": last.events.killed ?? 0,
					"seized": last.events.seized ?? 0
				}), "orange"));
		}
		if (village.noTools)
			lines.push(coloredText(translate("No stone: makeshift tools slow the work."), "orange"));
		if (village.hungry)
			lines.push(coloredText(translate("Hunger slows the work."), "orange"));
		const victory = Engine.GuiInterfaceCall("WoikosGetVictory");
		if (victory)
			lines.push(g_WoikosVictoryText(victory, player));

		Engine.GetGUIObjectByName("woikosVillageText").caption = lines.join("\n");
		panel.size.bottom = panel.size.top + 10 + 17 * lines.length;
	}
};

/**
 * One line about the population target to hold.
 */
function g_WoikosVictoryText(victory, player)
{
	const holding = victory.holders.find(holder => holder.player == player);
	return sprintf(translate("Goal: hold %(target)s people for %(years)s years%(progress)s"), {
		"target": victory.target,
		"years": victory.holdYears,
		"progress": holding ? sprintf(translate(" — held %(held)s years"), { "held": Math.floor(holding.years) }) : ""
	});
}
