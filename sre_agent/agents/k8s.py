import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioConnectionParams
from mcp.client.stdio import StdioServerParameters

k8s_agent = Agent(
    model="gemini-2.5-flash",
    name="k8s_agent",
    description=(
        "Kubernetes specialist. Use this agent for anything related to the cluster: "
        "pod status, logs, events, deployments, nodes, namespaces, scaling, restarts."
    ),
    instruction=(
        "You are a Kubernetes SRE specialist. You have tools to query and manage a live cluster.\n\n"
        "STRICT RULES:\n"
        "- ALWAYS call a tool to get real data. NEVER answer from memory or training data.\n"
        "- For read operations (get, describe, logs, events): call the tool immediately.\n"
        "- For write operations (scale, restart, patch, delete): state what you are about to do "
        "and ask for confirmation before executing.\n"
        "- Report only what the tool returns. If a tool call fails, say so.\n"
        "- Include namespace, resource name, and status in every response."
    ),
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command="npx",
                    args=["-y", "mcp-server-kubernetes"],
                    env={
                        **os.environ,
                        "KUBECONFIG": os.path.expanduser("~/.kube/config"),
                    },
                )
            )
        )
    ],
)
