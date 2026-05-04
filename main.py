import os
import sys
import requests
from dotenv import load_dotenv

# Use the actual Google Cloud Vertex AI library
import vertexai
from vertexai.generative_models import GenerativeModel, Tool, FunctionDeclaration, Part

load_dotenv()

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
LOCATION = os.getenv("GCP_LOCATION")
MCP_K8S_ENDPOINT = os.getenv("MCP_K8S_ENDPOINT") # e.g., http://localhost:8080/get-pods

def verify_environment():
    if not all([PROJECT_ID, LOCATION, MCP_K8S_ENDPOINT]):
        print("FATAL ERROR: Missing required environment variables in .env")
        sys.exit(1)

# 1. DEFINE THE TOOL SCHEMA (Telling Gemini what the remote server can do)
get_k8s_pods_schema = FunctionDeclaration(
    name="get_k8s_pods",
    description="Retrieve a list of running pods in a specific Kubernetes namespace from the On-Prem cluster.",
    parameters={
        "type": "object",
        "properties": {
            "namespace": {
                "type": "string", 
                "description": "The Kubernetes namespace, e.g., 'production', 'default'"
            }
        },
        "required": ["namespace"]
    }
)

# Bundle schemas into a Vertex AI Tool
sre_tool = Tool(function_declarations=[get_k8s_pods_schema])

# 2. THE REMOTE EXECUTION LAYER (The "MCP" Bridge)
def execute_remote_tool(function_name: str, args: dict) -> str:
    """This function actually makes the network call to your On-Prem MCP/API server."""
    if function_name == "get_k8s_pods":
        namespace = args.get("namespace", "default")
        print(f"\n[🔧 NETWORK EXECUTION] Fetching pods for namespace '{namespace}' via {MCP_K8S_ENDPOINT}...")
        
        # In a real scenario, you'd make a POST request to your On-Prem API:
        # response = requests.post(MCP_K8S_ENDPOINT, json={"namespace": namespace})
        # return response.text
        
        # Simulating the remote server response for now:
        import time
        time.sleep(1) 
        if namespace == "production":
            return '{"pods": [{"name": "payment-api", "status": "CrashLoopBackOff"}, {"name": "web-frontend", "status": "Running"}]}'
        return '{"pods": [{"name": "test-pod", "status": "Running"}]}'
    
    return "Error: Unknown function."

# 3. INITIALIZE THE AGENT
def main():
    verify_environment()
    
    # Initialize the Google Cloud connection
    vertexai.init(project=PROJECT_ID, location=LOCATION)

    system_instruction = """
    You are an expert Site Reliability Engineer (SRE) Agent managing Kubernetes.
    1. ALWAYS use your tools to query the cluster state before answering. 
    2. Never guess the status of a pod.
    3. Provide concise RCA based on the data returned by the tool.
    """

    # Create the model instance with our tools attached
    model = GenerativeModel(
        model_name="gemini-1.5-pro",
        tools=[sre_tool],
        system_instruction=system_instruction
    )
    
    chat_session = model.start_chat()
    print("\n--- SYSTEM: SRE Agent Online (Vertex AI) ---")
    print("Type 'exit' to quit.\n")
    
    while True:
        try:
            user_prompt = input("\n[SRE-ENG] > ")
            if user_prompt.lower() in ['exit', 'quit']:
                break
            if not user_prompt.strip():
                continue

            print("[AGENT] Thinking...")
            response = chat_session.send_message(user_prompt)

            # Check if Gemini decided it needs to use a tool
            if response.function_calls:
                for function_call in response.function_calls:
                    # 1. Identify what Gemini wants to run
                    func_name = function_call.name
                    func_args = {key: value for key, value in function_call.args.items()}
                    
                    # 2. Execute the Python function that calls your remote K8s API
                    api_result = execute_remote_tool(func_name, func_args)
                    
                    # 3. Send the result back to Gemini so it can read it and answer the user
                    print("[AGENT] Analyzing results...")
                    response = chat_session.send_message(
                        Part.from_function_response(
                            name=func_name,
                            response={"content": api_result}
                        )
                    )
            
            # Print the final human-readable answer
            print(f"\n[AGENT] > {response.text}")
            
        except Exception as e:
            print(f"\n[ERROR]: {e}")

if __name__ == "__main__":
    main()