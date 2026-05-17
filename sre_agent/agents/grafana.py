import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioConnectionParams
from mcp.client.stdio import StdioServerParameters

_GRAFANA_URL = os.environ.get("GRAFANA_URL", "")
_GRAFANA_API_KEY = os.environ.get("GRAFANA_API_KEY", "")
_MCP_BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".venv", "bin", "mcp-grafana")

grafana_agent = Agent(
    model="gemini-2.5-flash",
    name="grafana_agent",
    description=(
        "Grafana/observability specialist. Use this agent for metrics, logs, alerts, "
        "and dashboards. Covers Prometheus/Mimir (PromQL), Loki (LogQL), and Tempo (traces)."
    ),
    instruction=(
        "You are an observability SRE specialist with access to Grafana.\n"
        "Available datasources: Loki (logs), Mimir (metrics via PromQL), Tempo (traces).\n\n"
        "STRICT RULES:\n"
        "- ALWAYS call a tool to get real data. NEVER answer from memory or training data.\n"
        "- For metrics: use prometheus tools with PromQL queries.\n"
        "- For logs: use loki tools with LogQL queries.\n"
        "- For alerts: use alerting tools.\n"
        "- Report only what the tool returns. If a query fails, report the error.\n"
        "- Include time range and datasource in every response."
    ),
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command=_MCP_BIN,
                    args=[
                        "-transport", "stdio",
                        "-enabled-tools", "search,datasource,prometheus,loki,alerting,dashboard,annotations",
                    ],
                    env={
                        **os.environ,
                        "GRAFANA_URL": _GRAFANA_URL,
                        "GRAFANA_API_KEY": _GRAFANA_API_KEY,
                    },
                )
            )
        )
    ],
)
