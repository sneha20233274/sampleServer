import asyncio
from rich.console import Console
from rich.table import Table
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
from config import GROQ_API_KEY



# Create a rich console for colorful output
console = Console()


async def main():
    # 🌍 Connect to all MCP servers
    client = MultiServerMCPClient(
        {
            "weather": {
                "url": "https://toolsproject.onrender.com/weather/mcp",
                "transport": "streamable_http",
            },
            "events": {
                "url": "https://toolsproject.onrender.com/events/mcp",
                "transport": "streamable_http",
            },
            "map": {
                "url": "https://toolsproject.onrender.com/maps/mcp",
                "transport": "streamable_http",
            },
        }
    )
    tools = await client.get_tools()
    table = Table(title="Available MCP Tools")
    table.add_column("Tool Name", style="cyan")
    table.add_column("Description", style="green")

    for tool in tools:
        table.add_row(tool.name, tool.description or "—")

    console.print(table)
    model = ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=GROQ_API_KEY,
        temperature=0.3,
        max_tokens=4096,
    )
    agent = create_react_agent(model=model, tools=tools)
    user_prompt = "Plan a 1-week trip to Goa with sightseeing and local events."

    console.rule("[bold blue]User Query[/bold blue]")
    console.print(f"[bold yellow]{user_prompt}[/bold yellow]\n")
    response = await agent.ainvoke({"messages": [{"role": "user", "content": user_prompt}]})
    console.rule("[bold green]Trip Planner AI Response[/bold green]")
    for msg in response["messages"]:
        msg_type = msg.__class__.__name__
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            console.print(f"[bold magenta]{msg_type} → Tool Calls:[/bold magenta] {msg.tool_calls}")
        if msg.content:
            console.print(f"[white]{msg.content}[/white]\n")

    console.rule("[bold blue]End of Response[/bold blue]")


if __name__ == "__main__":
    asyncio.run(main())