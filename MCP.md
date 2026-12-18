# MCP (development only)
The app does not need MCP to run. These help an AI coding assistant. Config format varies by client; check its docs.
## Servers
- **Filesystem:** read and edit this project only.
- **GitHub:** read issues and pull requests.
- **Browser (Playwright):** check local UI.
## Configuration
```json
{"mcpServers":{
 "filesystem":{"command":"npx","args":["-y","@modelcontextprotocol/server-filesystem","/absolute/path/to/project"]},
 "github":{"type":"http","url":"https://api.githubcopilot.com/mcp/","headers":{"Authorization":"Bearer ${GITHUB_TOKEN}"}},
 "playwright":{"command":"npx","args":["-y","@playwright/mcp"]}
}}
```
Pin package versions before use. On Windows some clients need `cmd /c npx`.
Database access: add a maintained PostgreSQL MCP server only if needed, with a read-only role on the local database.
## Permissions
Allowed: read, search, edit project files, open localhost.
Confirm first: writes to GitHub, deletes, installs.
Blocked: production data, `.env`, secrets, force push. Use a read-only GitHub token by default.
## Test
Ask the assistant to list the project files, list open issues, and open http://localhost:5173.
## Troubleshooting
Server not starting: check Node and path. 401: check token and variable expansion. Tool missing: restart the client.
