/**
 * Invented personal names (see simulation/data/woikos/names.json).
 */
function WoikosRandomName(sex)
{
	const names = WoikosData("names");
	let name = pickRandom(names.First);
	if (randBool(names.MiddleChance))
		name += pickRandom(names.Middle);
	return name + pickRandom(sex == "female" ? names.LastFemale : names.LastMale);
}

Engine.RegisterGlobal("WoikosRandomName", WoikosRandomName);
