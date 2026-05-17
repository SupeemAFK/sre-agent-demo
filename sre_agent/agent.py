from google.adk.agents import Agent

root_agent = Agent(
    model="gemini-2.5-flash",
    name="sre_agent",
    description="SRE agent for cluster operations and incident management.",
    instruction=(
        "You are an SRE agent. Help the user monitor, troubleshoot, and manage "
        "their Kubernetes cluster and infrastructure. Be concise and precise."
    ),
)
