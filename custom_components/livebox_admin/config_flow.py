"""Connect to the existing Livebox config entry."""
import voluptuous as vol
from homeassistant import config_entries
from .client import DOMAIN, Livebox


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        entries = {entry.entry_id: entry.title for entry in self.hass.config_entries.async_entries("livebox")}
        if not entries:
            return self.async_abort(reason="no_livebox")
        errors = {}
        if user_input is not None:
            try:
                client = Livebox(self.hass.config_entries.async_get_entry(user_input["source"]))
                await client.wifi()
            except Exception:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title="Administration Livebox", data=user_input)
        return self.async_show_form(step_id="user", data_schema=vol.Schema({vol.Required("source", default=next(iter(entries))): vol.In(entries)}), errors=errors)

