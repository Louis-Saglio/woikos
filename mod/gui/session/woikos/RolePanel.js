/**
 * The weapon menu: shown when the selection holds people old enough to
 * fight; each button gives the selected people that weapon.
 */
var g_WoikosRolePanel = {
	"roles": ["unarmed", "bow", "axe", "adze"],

	"names": {
		"unarmed": markForTranslation("Unarmed"),
		"bow": markForTranslation("Bow"),
		"axe": markForTranslation("Axe"),
		"adze": markForTranslation("Adze")
	},

	"descriptions": {
		"unarmed": markForTranslation("No weapon: a knife for butchering and self-defence."),
		"bow": markForTranslation("Self bow with flint-tipped arrows. Hunting experience makes a better archer."),
		"axe": markForTranslation("Polished stone axe. Felling experience makes it hit harder."),
		"adze": markForTranslation("Shoe-last adze, the deadliest close weapon of the time. Building experience makes it hit harder.")
	},

	"update": function()
	{
		const panel = Engine.GetGUIObjectByName("woikosRolePanel");
		const people = this.getSelectedPeople();
		panel.hidden = !people.length;
		if (!people.length)
			return;

		const roles = new Set(people.map(state => state.woikos.person.role));
		this.roles.forEach((role, i) => {
			const button = Engine.GetGUIObjectByName("woikosRoleButton[" + i + "]");
			Engine.GetGUIObjectByName("woikosRoleIcon[" + i + "]").sprite = "stretched:session/icons/woikos/role_" + role + ".png";
			Engine.GetGUIObjectByName("woikosRoleSelected[" + i + "]").hidden = !roles.has(role);
			button.tooltip = setStringTags(translate(this.names[role]), g_TooltipTextFormats.namePrimaryBig) + "\n" +
				translate(this.descriptions[role]);
			button.onPress = () => this.setRole(people, role);
		});
	},

	"getSelectedPeople": function()
	{
		return g_Selection.toList()
			.map(entity => GetEntityState(entity))
			.filter(state => state && state.woikos && state.woikos.person &&
				state.woikos.person.stage != "child" && controlsPlayer(state.player));
	},

	"setRole": function(people, role)
	{
		Engine.PostNetworkCommand({
			"type": "woikos-set-role",
			"entities": people.map(state => state.id),
			"role": role
		});
	}
};
