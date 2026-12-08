# Vyogo AI

[![CI](https://github.com/vyogotech/frappe_ai/actions/workflows/ci.yml/badge.svg)](https://github.com/vyogotech/frappe_ai/actions/workflows/ci.yml)

**Vyogo AI** by [Vyogo Technologies](https://vyogo.com) is an in-desk AI assistant for Frappe and ERPNext. It streams answers from the Vyogo AI agent over HTTP and renders markdown prose plus structured KPI / chart / table blocks in a chat sidebar. The repository and Frappe app module are named `frappe_ai`.

## Features

- Chat sidebar embedded in the Frappe desk, toggled from the navbar or a custom keyboard shortcut
- Streamed responses relayed through `frappe.realtime` (no separate SSE proxy in the browser)
- Per-user conversation history persisted as `AI Chat Session` / `AI Chat Message` doctypes
- Page-context forwarding: the agent sees the user's current route / doctype / docname for grounded answers
- Per-turn model selection and uploaded file attachment forwarding (`start_stream(model=..., attachments=...)`)
- Authentication via the user's existing `sid` cookie — no extra OAuth client to provision
- Headless React / Google A2UI frontend support: clients such as `frappe-react-ui` connect directly to `frappe_ai.api.chat.*` + `frappe.realtime` and render the agent's framework-agnostic JSON blocks natively in React/shadcn without loading the Vue desk sidebar
- Multi-site aware: every request to the agent names the site it came from, so one agent can serve many sites on a shared bench
- Writes need the user's say: a create, update or delete the assistant wants to make shows an Allow / Deny card, and runs only on a one-time token this app mints and the MCP server redeems. An administrator can auto-approve creates and updates, auto-approve everything, or make the assistant read-only

## Installation

```bash
bench get-app https://github.com/vyogotech/frappe_ai
bench --site your-site install-app frappe_ai
bench restart
```

Then set the agent URL in `sites/your-site/site_config.json`:

```json
{
  "frappe_ai_agent_url": "http://localhost:8484"
}
```

And open `/app/ai-assistant-settings` to toggle **Enabled**.

Or install the released package with [FPM](https://github.com/vyogotech/fpm), which ships the compiled desk bundle and needs no build step on the bench:

```bash
fpm repo add vyogo https://fpm.vyogo.tech --username <user>   # or: fpm repo add ghcr ghcr.io/vyogotech/fpm --type oci
fpm install vyogotech/frappe_ai --bench-path /path/to/bench --site your-site
```

See [QUICKSTART.md](QUICKSTART.md) for a 5-minute walkthrough or [INSTALLATION.md](INSTALLATION.md) for the full guide.

## Connect to FrappeForge

This app also lets a site owner connect the site to FrappeForge, the AI engineering workspace for Frappe. FrappeForge can then read customizations and propose releases that a System Manager approves, with a change log and one-click rollback. See [docs/FRAPPEFORGE.md](docs/FRAPPEFORGE.md).

## Usage

Click the AI button in the navbar (or press your configured shortcut) and type a query. Examples:

- "Show me all open projects"
- "What are the top customers by revenue?"
- "List pending sales orders"

## Chat API

The Python relay and metadata endpoints are whitelisted for both the built-in Vue Desk sidebar and external Frappe frontends (such as `frappe-react-ui`):

| Endpoint | Purpose |
| --- | --- |
| `frappe_ai.api.get_settings` | Returns sidebar availability, branding, width, and shortcut settings |
| `frappe_ai.api.chat.get_models` | Lists models discovered by the agent alongside `default` and the caller's `current` pick |
| `frappe_ai.api.chat.set_model(model)` | Persists the caller's preferred model after validating it against `get_models` |
| `frappe_ai.api.chat.start_stream(message, session_id?, page_context?, confirmation?, model?, attachments?)` | Enqueues the background relay (`queue=long`); streams chunks on `frappe_ai:chunk:<session_id>` |
| `frappe_ai.api.chat.cancel_stream(session_id)` | Signals an in-flight relay worker to stop cleanly |
| `frappe_ai.api.chat.list_sessions(limit=30)` | Returns the caller's recent conversations (`{"sessions": [{id, title, updated}]}`) |
| `frappe_ai.api.chat.get_recent_messages(limit=50, session_id?)` | Loads message history (including persisted structured `blocks`) for the latest or chosen session |

## Configuration

| Where | Key | Purpose |
| --- | --- | --- |
| `site_config.json` | `frappe_ai_agent_url` | Agent endpoint (authoritative) |
| `site_config.json` | `frappe_ai_max_auto_approved_writes` | How many auto-approved writes one message may chain before the next one shows a card again (default 20) |
| AI Assistant Settings | `enabled` | Master switch |
| AI Assistant Settings | `write_approval` | What happens when the assistant wants to change data: ask every time (default), auto-approve creates and updates, auto-approve all changes, or read only |
| AI Assistant Settings | `allow_session_auto_approve` | Adds "Allow all in this conversation" to the card (creates and updates only; deletes always ask) |
| AI Assistant Settings | `timeout` | Per-request timeout (1–300s) |
| AI Assistant Settings | `sidebar_width` | Sidebar width in px (300–600) |
| AI Assistant Settings | `keyboard_shortcut` | Toggle combo (e.g. `Alt+/`) |

## License

MIT
