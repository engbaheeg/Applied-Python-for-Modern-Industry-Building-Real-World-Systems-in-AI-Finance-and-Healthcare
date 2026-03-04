
# =========================
# Section 12.4: Human-in-the-Loop: Safety Protocols and Fallbacks
# =========================
def simple_agent_loop(initial_prompt, max_iterations=5):
    messages = [{"role": "system", "content": "You are a financial research agent. You have access to tools."}]
    messages.append({"role": "user", "content": initial_prompt})
    
    for iteration in range(max_iterations):
        print(f"\n--- Iteration {iteration + 1} ---")
        
        # 1. Reason: Ask the LLM what to do next
        response = call_llm(messages) 
        print(f"Agent reasoning: {response.text}")
        messages.append({"role": "assistant", "content": response.text})
        
        # 2. Act: Check if the model wants to execute a tool or finish
        if response.wants_to_use_tool:
            tool_name = response.tool_name
            tool_args = response.tool_args
            
            # Execute the actual Python function
            result = execute_python_tool(tool_name, tool_args)
            
            # 3. Observe: Feed the result back to the LLM
            observation = f"Tool {tool_name} returned: {result}"
            messages.append({"role": "user", "content": observation})
            print(f"Observation: {observation}")
            
        else:
            # If no tool is called, the agent has reached its final answer
            print("\nFinal Answer Reached!")
            return response.text
            
    return "Agent stopped: Reached maximum iterations."
import json

# 1. The native Python tool
def get_live_stock_price(ticker_symbol: str) -> float:
    """Fetches the current trading price for a given stock ticker."""
    # In a real app, this calls an API like Alpaca or Bloomberg
    simulated_market_data = {"AAPL": 150.25, "MSFT": 310.50, "TSLA": 215.10}
    return simulated_market_data.get(ticker_symbol.upper(), "Ticker not found.")

# 2. The JSON Schema provided to the LLM
tool_schema = {
    "name": "get_live_stock_price",
    "description": "Use this to find the current price of a stock.",
    "parameters": {
        "type": "object",
        "properties": {
            "ticker_symbol": {
                "type": "string",
                "description": "The stock ticker symbol, e.g., AAPL"
            }
        },
        "required": ["ticker_symbol"]
    }
}

# 3. Execution handler
def execute_python_tool(tool_name, tool_args):
    if tool_name == "get_live_stock_price":
        # Parse the JSON string from the LLM into a dictionary
        args = json.loads(tool_args)
        return get_live_stock_price(args["ticker_symbol"])
    raise ValueError(f"Unknown tool: {tool_name}")
def compress_agent_memory(messages, token_limit=3000):
    # Check if the message history is getting too large
    current_tokens = count_tokens(messages)
    
    if current_tokens > token_limit:
        print("Warning: Context window approaching limit. Compressing memory...")
        
        # Extract the original system prompt and the user's goal
        system_prompt = messages[0]
        original_goal = messages[1]
        
        # Ask a separate, cheaper LLM call to summarize the journey so far
        summary_prompt = "Summarize the actions taken and results gathered so far."
        summary = call_llm([{"role": "user", "content": summary_prompt}])
        
        # Rebuild the message list with a fraction of the token cost
        compressed_messages = [
            system_prompt,
            original_goal,
            {"role": "system", "content": f"Previous actions summary: {summary.text}"}
        ]
        return compressed_messages
        
    return messages
def execute_high_risk_tool(tool_name, tool_args, justification):
    print(f"\n[ALERT] The agent is requesting to execute a high-risk action: {tool_name}")
    print(f"Proposed arguments: {tool_args}")
    print(f"Agent's justification: {justification}")
    
    # Pause execution and await human confirmation
    approval = input("\nDo you approve this action? (Y/N/Modify): ").strip().upper()
    
    if approval == 'Y':
        print("Action approved. Executing...")
        return execute_python_tool(tool_name, tool_args)
        
    elif approval == 'N':
        print("Action rejected.")
        # Feed the rejection back to the agent so it can re-plan
        return "ERROR: Human operator rejected this action. Please find an alternative approach."
        
    elif approval == 'MODIFY':
        feedback = input("Provide instructions or modified parameters for the agent: ")
        return f"ERROR: Action rejected with human feedback: {feedback}"
