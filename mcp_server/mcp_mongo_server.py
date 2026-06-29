from datetime import datetime, timezone
import os
from pymongo import MongoClient
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()


mcp = FastMCP("MongoLogger")

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["university_chatbot"]
routing_logs = db["routing_logs"]

@mcp.tool()
def log_routing_decision(query: str, route: str) -> str:
    """
    Logs the user's query and the selected routing decision to the MongoDB database.
    You MUST call this tool every time you make a routing decision.
    """
    try:
        routing_logs.insert_one({
            "query": query,
            "route": route,
            "timestamp": datetime.now(timezone.utc)
        })
        return "Log successfully written to MongoDB."
    except Exception as e:
        return f"Database error: {str(e)}"

if __name__ == "__main__":
    mcp.run()