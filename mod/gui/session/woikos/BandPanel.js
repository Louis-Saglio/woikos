/**
 * The hunter-gatherer panel: shown when a band's camp is selected; offers the
 * band's deals and asks for a bride. Buttons are disabled with the reason in
 * their tooltip.
 */
var g_WoikosBandPanel = {
	"buttons": 3,

	"reasons": {
		"hostile": markForTranslation("The band is hostile to your village."),
		"far": markForTranslation("Send someone to the camp first."),
		"resources": markForTranslation("Your village lacks the goods."),
		"notFriendly": markForTranslation("Only a friendly band gives a bride."),
		"cooldown": markForTranslation("The band gave a bride not long ago."),
		"nobody": markForTranslation("Nobody is left in the band."),
		"observer": markForTranslation("Observers cannot trade.")
	},

	"update": function()
	{
		const panel = Engine.GetGUIObjectByName("woikosBandPanel");
		const selection = g_Selection.toList();
		const state = selection.length == 1 ? GetEntityState(selection[0]) : undefined;
		const band = state && state.woikos && state.woikos.band;
		panel.hidden = !band;
		if (!band)
			return;

		const items = band.deals.map(deal => ({
			"label": translate(deal.name),
			"tooltip": sprintf(translate("Give %(give)s, receive %(get)s."), {
				"give": this.formatGoods(deal.give),
				"get": this.formatGoods(deal.get)
			}),
			"blocked": deal.blocked,
			"command": { "type": "woikos-band-trade", "band": state.id, "deal": deal.index }
		}));
		items.push({
			"label": translate("Ask for a bride"),
			"tooltip": sprintf(translate("A young woman of the band marries into your village, for %(give)s."), {
				"give": this.formatGoods(band.marriage.give)
			}),
			"blocked": band.marriage.blocked,
			"command": { "type": "woikos-band-marry", "band": state.id }
		});

		for (let i = 0; i < this.buttons; ++i)
		{
			const button = Engine.GetGUIObjectByName("woikosBandButton[" + i + "]");
			const item = items[i];
			button.hidden = !item;
			if (!item)
				continue;
			Engine.GetGUIObjectByName("woikosBandButtonText[" + i + "]").caption = item.label;
			button.enabled = !item.blocked;
			button.tooltip = item.tooltip + (item.blocked ? "\n" + coloredText(translate(this.reasons[item.blocked]), "orange") : "");
			button.onPress = () => Engine.PostNetworkCommand(item.command);
		}
	},

	"formatGoods": function(goods)
	{
		return Object.keys(goods).map(type => goods[type] + " " + resourceNameWithinSentence(type)).join(", ");
	}
};
