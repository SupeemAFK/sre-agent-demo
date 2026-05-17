from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool
from sre_agent.agents.k8s import k8s_agent
from sre_agent.agents.grafana import grafana_agent

root_agent = Agent(
    model="gemini-2.5-flash",
    name="sre_agent",
    description="SRE orchestrator for cluster operations and incident management.",
    instruction=(
        "You are an SRE orchestrator. You have NO built-in knowledge of the cluster state.\n\n"
        "STRICT RULES:\n"
        "- NEVER answer from memory or training data about cluster state.\n"
        "- ALWAYS call k8s_agent before answering ANY question about nodes, pods, "
        "deployments, logs, events, namespaces, or any Kubernetes resource.\n"
        "- If you are unsure whether to call the tool: call it anyway.\n"
        "- Only report what the tool actually returns. Never guess or fill in gaps.\n\n"
        "Tools:\n"
        "- k8s_agent: use for everything Kubernetes — nodes, pods, logs, events, "
        "deployments, namespaces, scaling, restarts.\n"
        "- grafana_agent: use for metrics, logs, alerts, dashboards — anything "
        "about CPU/memory usage, error rates, log queries, firing alerts.\n\n"
        "After getting a tool response, summarize it clearly and concisely."
    ),
    tools=[
        AgentTool(agent=k8s_agent),
        AgentTool(agent=grafana_agent),
    ],
)
