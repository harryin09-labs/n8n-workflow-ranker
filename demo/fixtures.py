"""Independently authored synthetic metadata and graph examples.

These are analysis fixtures, not executable or published n8n templates.
All creator labels, IDs, dates and view counts are fictional test values.
"""


def node(name, kind, parameters=None, credential=None):
    result = {"name": name, "type": kind, "typeVersion": 1,
              "parameters": parameters or {}}
    if credential:
        result["credentials"] = {credential: {"id": "synthetic-reference"}}
    return result


def edge(target, channel="main"):
    return {channel: [[{"node": target, "type": channel, "index": 0}]]}


def example(wid, title, description, nodes, connections, categories,
            views=120, verified=False):
    return {"workflow": {
        "id": wid, "name": title, "description": description,
        "totalViews": views, "recentViews": 3, "price": 0.0,
        "createdAt": "2026-01-01T00:00:00Z",
        "user": {"name": "HSL Synthetic Creator", "username": "hsl-demo",
                 "bio": "Fictional demonstration identity", "verified": verified},
        "categories": [{"name": c} for c in categories],
        "workflow": {"nodes": nodes, "connections": connections},
    }}


def spreadsheet_example():
    return example(
        900000001, "HSL Demo Spreadsheet Inventory Ledger",
        "Read a fictional inventory sheet, transform the rows and store them in a local database.",
        [
            node("Load Inventory", "n8n-nodes-base.readBinaryFile", {"filePath": "/demo/inventory.xlsx"}),
            node("Parse Rows", "n8n-nodes-base.spreadsheetFile", {"operation": "fromFile"}),
            node("Store Inventory", "n8n-nodes-base.postgres", {"operation": "insert", "table": "demo_inventory"}, "postgres"),
        ],
        {"Load Inventory": edge("Parse Rows"), "Parse Rows": edge("Store Inventory")},
        ["Engineering"], views=13545, verified=True,
    )


def rag_example():
    return example(
        900000002, "HSL Demo Library Question Router",
        "Route a fictional library question through an AI RAG agent and return a sample answer.",
        [
            node("Receive Question", "n8n-nodes-base.webhook", {"path": "demo-library", "httpMethod": "POST", "authentication": "headerAuth"}),
            node("Library Agent", "@n8n/n8n-nodes-langchain.agent", {"systemMessage": "Answer fictional library questions only."}),
            node("Language Model", "@n8n/n8n-nodes-langchain.lmChatOpenAi", {"model": "demo-model"}, "openAiApi"),
            node("Book Index", "@n8n/n8n-nodes-langchain.vectorStoreSupabase", {"tableName": "demo_books"}, "supabaseApi"),
            node("Sample Reply", "n8n-nodes-base.telegram", {"chatId": "synthetic", "text": "Sample reply."}, "telegramApi"),
        ],
        {"Receive Question": edge("Library Agent"),
         "Library Agent": edge("Sample Reply"),
         "Language Model": edge("Library Agent", "ai_languageModel"),
         "Book Index": edge("Library Agent", "ai_tool")},
        ["AI", "AI RAG"], views=2462,
    )


def sample_workflows():
    samples = [spreadsheet_example(), rag_example()]
    for offset, title, description, action, category in [
        (3, "Daily Productivity Digest", "Summarize fictional daily tasks for a personal routine.", "telegram", "Productivity"),
        (4, "Appointment Reminder", "Send a fictional appointment reminder from a schedule.", "googleCalendar", "Business"),
        (5, "Inventory Threshold Alert", "Check fictional stock counts and prepare a notification.", "postgres", "Operations"),
        (6, "Expense Journal", "Record fictional expense summaries in a spreadsheet.", "googleSheets", "Finance"),
        (7, "Website Status Journal", "Log a fictional website status result for engineering review.", "httpRequest", "Engineering"),
        (8, "Support Ticket Digest", "Prepare a daily summary of fictional support tickets.", "slack", "Support"),
    ]:
        samples.append(example(
            900000000 + offset, "HSL Demo " + title, description,
            [node("Schedule", "n8n-nodes-base.scheduleTrigger"),
             node("Prepare Record", "n8n-nodes-base.set"),
             node("Sample Action", "n8n-nodes-base." + action)],
            {"Schedule": edge("Prepare Record"), "Prepare Record": edge("Sample Action")},
            [category], views=offset * 17,
        ))
    return samples
