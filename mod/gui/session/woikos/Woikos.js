/**
 * Woikos's session GUI: refreshes the village panel and the role buttons a
 * few times a second, and adds who a person is to the selection details.
 */
var g_Woikos = {
	"refreshInterval": 500,
	"lastRefresh": 0,

	"onTick": function()
	{
		const now = Date.now();
		if (now - this.lastRefresh < this.refreshInterval)
			return;
		this.lastRefresh = now;
		g_WoikosVillagePanel.update();
		g_WoikosRolePanel.update();
		g_WoikosBandPanel.update();
	}
};
