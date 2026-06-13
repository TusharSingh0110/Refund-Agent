import os
import json
import random
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from typing import Annotated, TypedDict
from langchain_groq import ChatGroq
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.tools import tool

app = Flask(__name__, static_folder=".")

os.environ["GROQ_API_KEY"] = os.environ.get("GROQ_API_KEY", "your_api_key_here")


# MOCK DATABASE (15 Profiles)
CRM = [
    {"id": "C001", "name": "Priya Sharma", "email": "priya@gmail.com", "orders": [{"id": "ORD-1001", "item": "Wireless Headphones", "amount": 4999, "date": "2026-06-05", "status": "delivered"}]},
    {"id": "C002", "name": "Deepa Nair", "email": "deepa@gmail.com", "orders": [{"id": "ORD-1002", "item": "Python Mastery eBook", "amount": 499, "date": "2026-06-10", "status": "delivered", "digital": True}]},
    {"id": "C003", "name": "Arjun Kapoor", "email": "arjun@gmail.com", "orders": [{"id": "ORD-1003", "item": "Bluetooth Speaker", "amount": 1999, "date": "2026-06-12", "status": "delivered", "damaged": True}]},
    {"id": "C004", "name": "Rahul Mehta", "email": "rahul@yahoo.com", "orders": [{"id": "ORD-1004", "item": "Running Shoes", "amount": 2999, "date": "2026-04-15", "status": "delivered"}]},
    {"id": "C005", "name": "Ananya Iyer", "email": "ananya@gmail.com", "orders": [{"id": "ORD-1005A", "item": "Yoga Mat", "amount": 899, "date": "2026-06-01", "status": "delivered"}, {"id": "ORD-1005B", "item": "Meditation App", "amount": 299, "date": "2026-06-02", "status": "delivered", "digital": True}]},
    {"id": "C006", "name": "Vikram Singh", "email": "vikram@outlook.com", "orders": [{"id": "ORD-1006", "item": "Coffee Maker", "amount": 3499, "date": "2026-06-13", "status": "in_transit"}]},
    {"id": "C007", "name": "Meena Krishnan", "email": "meena@rediff.com", "orders": [{"id": "ORD-1007", "item": "Formal Shirt", "amount": 1299, "date": "2026-05-20", "status": "delivered"}]},
    {"id": "C008", "name": "Sanjay Bose", "email": "sanjay@gmail.com", "orders": [{"id": "ORD-1008", "item": "Laptop Stand", "amount": 799, "date": "2026-05-25", "status": "delivered"}]},
    {"id": "C009", "name": "Ritu Agarwal", "email": "ritu@hotmail.com", "orders": [{"id": "ORD-1009", "item": "Perfume Set", "amount": 2499, "date": "2026-06-11", "status": "in_transit"}]},
    {"id": "C010", "name": "Nikhil Verma", "email": "nikhil@gmail.com", "orders": [{"id": "ORD-1010", "item": "Gaming Controller", "amount": 3999, "date": "2026-05-28", "status": "delivered"}]},
    {"id": "C011", "name": "Sunita Patel", "email": "sunita@gmail.com", "orders": [{"id": "ORD-1011", "item": "Air Purifier", "amount": 8999, "date": "2026-06-05", "status": "delivered", "damaged": True}]},
    {"id": "C012", "name": "Karan Malhotra", "email": "karan@gmail.com", "orders": [{"id": "ORD-1012", "item": "Smartwatch", "amount": 5499, "date": "2026-03-10", "status": "delivered"}]},
    {"id": "C013", "name": "Pooja Gupta", "email": "pooja@yahoo.com", "orders": [{"id": "ORD-1013", "item": "Digital Marketing Video Course", "amount": 1999, "date": "2026-06-08", "status": "delivered", "digital": True}]},
    {"id": "C014", "name": "Amit Joshi", "email": "amit@gmail.com", "orders": [{"id": "ORD-1014A", "item": "Sneakers", "amount": 3299, "date": "2026-05-30", "status": "delivered"}, {"id": "ORD-1014B", "item": "Gym Bag", "amount": 1499, "date": "2026-05-30", "status": "delivered"}]},
    {"id": "C015", "name": "Lavanya Rao", "email": "lavanya@gmail.com", "orders": [{"id": "ORD-1015", "item": "Desk Lamp", "amount": 1199, "date": "2026-06-03", "status": "delivered"}]}
]

POLICY = """SHOPEASY REFUND POLICY:
R1: Refunds only within 30 days of delivery.
R2: Digital goods are COMPLETELY NON-REFUNDABLE.
R3: Items damaged on arrival = full refund, no time limit.
R4: Orders still in_transit cannot be refunded — must wait for delivery."""

@tool
def lookup_customer(email: str) -> str:
    """Look up a customer profile and order history by email address."""
    for c in CRM:
        if c["email"].lower() == email.lower():
            return json.dumps({"customer_id": c["id"], "name": c["name"], "orders": [{"order_id": o["id"], "item": o["item"]} for o in c["orders"]]})
    return json.dumps({"error": "Customer not found"})

@tool
def get_order_details(order_id: str) -> str:
    """Get full details of a specific order by order ID."""
    for c in CRM:
        for o in c["orders"]:
            if o["id"] == order_id: return json.dumps(o)
    return json.dumps({"error": "Order not found"})

@tool
def check_refund_eligibility(order_id: str, reason: str) -> str:
    """Check if an order qualifies for a refund based on company policy."""
    for c in CRM:
        for o in c["orders"]:
            if o["id"] == order_id:
                # 1. Damaged bypasses all rules
                if o.get("damaged"): 
                    return json.dumps({"eligible": True, "rule": "R3", "reason": "Damaged on arrival."})
                
                # 2. Digital items are non-refundable
                if o.get("digital"): 
                    return json.dumps({"eligible": False, "rule": "R2", "reason": "Digital item."})
                
                # 3. In transit cannot be refunded yet
                if o.get("status") == "in_transit": 
                    return json.dumps({"eligible": False, "rule": "R4", "reason": "Still in transit."})
                
                # 4. 30-Day Check
                try:
                    order_date = datetime.strptime(o["date"], "%Y-%m-%d")
                    days_old = (datetime.now() - order_date).days
                    if days_old > 30:
                        return json.dumps({"eligible": False, "rule": "R1", "reason": f"Order is {days_old} days old. Exceeds 30 days."})
                except ValueError:
                    pass
                
                return json.dumps({"eligible": True, "rule": "R1", "reason": "Within 30 days."})
                
    return json.dumps({"error": "Order not found"})

@tool
def process_refund(order_id: str, action: str, reason: str) -> str:
    """Approve or deny a refund. Action must be 'approve' or 'deny'."""
    if action == "approve":
        return json.dumps({"success": True, "status": "approved", "refund_id": f"REF-{random.randint(10000, 99999)}"})
    return json.dumps({"success": True, "status": "denied", "reason": reason})

tools = [lookup_customer, get_order_details, check_refund_eligibility, process_refund]
tool_node = {t.name: t for t in tools}


class State(TypedDict):
    messages: Annotated[list, add_messages]

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.2).bind_tools(tools)

def chatbot(state: State):
    return {"messages": [llm.invoke(state["messages"])]}

def tool_executor(state: State):
    last_msg = state["messages"][-1]
    responses = []
    for tc in last_msg.tool_calls:
        tool_func = tool_node[tc["name"]]
        result = tool_func.invoke(tc["args"])
        responses.append(ToolMessage(content=str(result), name=tc["name"], tool_call_id=tc["id"]))
    return {"messages": responses}

def route_tools(state: State):
    if state["messages"][-1].tool_calls:
        return "tools"
    return END

graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tools", tool_executor)
graph_builder.set_entry_point("chatbot")
graph_builder.add_conditional_edges("chatbot", route_tools, {"tools": "tools", END: END})
graph_builder.add_edge("tools", "chatbot")
agent_graph = graph_builder.compile()


@app.route("/")
def serve_html():
    return send_from_directory(".", "index.html")

@app.route("/style.css")
def serve_css():
    return send_from_directory(".", "style.css")

@app.route("/api/chat", methods=["POST"])
def api_chat():
    req_data = request.json
    user_msg = req_data.get("message", "")
    history_data = req_data.get("history", [])

    messages = [SystemMessage(content=f"You are a strict Refund AI. Follow policy:\n{POLICY}")]
    
    for h in history_data:
        if h["role"] == "user": 
            messages.append(HumanMessage(content=h["content"]))
        elif h["role"] == "assistant": 
            messages.append(AIMessage(content=h["content"]))
    
    messages.append(HumanMessage(content=user_msg))

    try:
        final_state = agent_graph.invoke({"messages": messages})
        
        logs = []
        for msg in final_state["messages"][len(messages):]:
            if getattr(msg, "type", None) == "ai" and hasattr(msg, "tool_calls") and msg.tool_calls:
                for tc in msg.tool_calls:
                    logs.append({"type": "tool", "title": f"⚙️ Agent called: {tc['name']}", "content": str(tc['args'])})
            elif getattr(msg, "type", None) == "tool":
                logs.append({"type": "result", "title": f"📊 Result from {msg.name}:", "content": msg.content})

        final_reply = final_state["messages"][-1].content
        
        
        history_data.append({"role": "user", "content": user_msg})
        history_data.append({"role": "assistant", "content": final_reply})

        return jsonify({"reply": final_reply, "logs": logs, "history": history_data})
        
    except Exception as e:
        print(f"Error executing graph: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("\nStarting RefundAI LangGraph Server...")
    print("Open http://127.0.0.1:5000 in your web browser\n")
    app.run(debug=True, port=5000)