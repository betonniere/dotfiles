# MCP Server Patterns — TypeScript

**SDK**: `@modelcontextprotocol/server` (v2)
**Schema**: Zod v4 (`zod/v4`)
**Transport**: `StdioServerTransport` (local) or `NodeStreamableHTTPServerTransport` (remote)

---

## Project structure

```
<name>-mcp-server/
├── package.json
├── tsconfig.json
├── src/
│   ├── index.ts          # Entry: server + transport
│   ├── config.ts         # Base URL, env vars
│   ├── client.ts         # HTTP client (fetch wrapper)
│   ├── auth.ts           # Auth header construction
│   └── tools/
│       ├── index.ts      # registerAllTools(server)
│       └── <tag>.ts      # One file per OpenAPI tag
└── README.md
```

## Minimal server

```typescript
import { McpServer, StdioServerTransport } from '@modelcontextprotocol/server';
import * as z from 'zod/v4';

const server = new McpServer({
  name: '<project>-mcp-server',
  version: '1.0.0',
});

server.registerTool(
  'get_system_overview',
  {
    title: 'System Overview',
    description: 'Aggregate system status across all components',
    inputSchema: z.object({}),
    annotations: { readOnlyHint: true },
  },
  async () => {
    const data = await db.query('SELECT ...');
    return { content: [{ type: 'text', text: JSON.stringify(data, null, 2) }] };
  },
);

const transport = new StdioServerTransport();
await server.connect(transport);
```

## Tool annotations

```typescript
// Read-only tool
server.registerTool('list_items', {
  description: 'List items',
  inputSchema: z.object({}),
  annotations: { readOnlyHint: true },
}, handler);

// Destructive tool
server.registerTool('delete_item', {
  description: 'Delete an item',
  inputSchema: z.object({ id: z.string() }),
  annotations: { destructiveHint: true },
}, handler);
```

## Error handling

```typescript
async (args) => {
  try {
    const res = await fetch(url);
    if (!res.ok) {
      return {
        content: [{ type: 'text', text: `HTTP ${res.status}: ${res.statusText}` }],
        isError: true,
      };
    }
    return { content: [{ type: 'text', text: await res.text() }] };
  } catch (error) {
    return {
      content: [{ type: 'text', text: `Failed: ${error instanceof Error ? error.message : String(error)}` }],
      isError: true,
    };
  }
};
```

## package.json essentials

```json
{
  "name": "@ateme/<project>-mcp-server",
  "version": "1.0.0",
  "type": "module",
  "bin": { "<api-name>-mcp-server": "dist/index.js" },
  "scripts": {
    "build": "tsc",
    "start": "node dist/index.js"
  },
  "dependencies": {
    "@modelcontextprotocol/server": "^2.0.0",
    "zod": "^3.25.0"
  },
  "devDependencies": {
    "typescript": "^5.8.0",
    "@types/node": "^22.0.0"
  }
}
```

## tsconfig.json

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "Node16",
    "moduleResolution": "Node16",
    "strict": true,
    "outDir": "./dist",
    "rootDir": "./src",
    "declaration": true,
    "esModuleInterop": true,
    "skipLibCheck": true
  },
  "include": ["src"]
}
```
