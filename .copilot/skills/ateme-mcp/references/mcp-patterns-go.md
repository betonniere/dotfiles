# MCP Server Patterns — Go

**SDK**: `github.com/modelcontextprotocol/go-sdk/mcp`
**Schema**: Struct tags with `json` + `jsonschema`
**Transport**: `mcp.StdioTransport{}` (local) or `mcp.StreamableHTTPHandler` (remote)

---

## Project structure

```
<name>-mcp-server/
├── go.mod
├── go.sum
├── main.go             # Entry: server + transport
├── config.go           # Base URL, env vars
├── client.go           # HTTP client
├── auth.go             # Auth header construction
├── tools/
│   └── <tag>.go        # One file per OpenAPI tag
└── README.md
```

## Minimal server

```go
package main

import (
	"context"
	"encoding/json"
	"log"
	"os"

	"github.com/modelcontextprotocol/go-sdk/mcp"
)

type OverviewInput struct{}

type OverviewOutput struct {
	Summary json.RawMessage `json:"summary"`
}

func GetSystemOverview(ctx context.Context, req *mcp.CallToolRequest, input OverviewInput) (
	*mcp.CallToolResult, OverviewOutput, error,
) {
	data, err := db.QueryContext(ctx, "SELECT ...")
	if err != nil {
		return nil, OverviewOutput{}, err
	}
	raw, _ := json.Marshal(data)
	return nil, OverviewOutput{Summary: raw}, nil
}

func main() {
	server := mcp.NewServer(
		&mcp.Implementation{Name: "<project>-mcp-server", Version: "1.0.0"},
		nil,
	)
	mcp.AddTool(server, &mcp.Tool{
		Name:        "get_system_overview",
		Description: "Aggregate system status across all components",
	}, GetSystemOverview)

	if err := server.Run(context.Background(), &mcp.StdioTransport{}); err != nil {
		log.Fatal(err)
	}
}

func baseURL() string {
	if u := os.Getenv("API_BASE_URL"); u != "" {
		return u
	}
	return "https://api.example.com"
}
```

## Tool input with struct tags

```go
type AnalyzeInput struct {
	StartDate string `json:"start_date" jsonschema:"required,description=Start date (ISO 8601)"`
	EndDate   string `json:"end_date"   jsonschema:"required,description=End date (ISO 8601)"`
	Metric    string `json:"metric,omitempty" jsonschema:"description=Metric to analyze"`
}
```

## go.mod essentials

```
module github.com/ateme/<project>-mcp-server

go 1.23

require github.com/modelcontextprotocol/go-sdk v1.4.0
```
