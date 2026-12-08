"""Read-only integration labels for namespace-qualified node types."""

import re

BASE = "n8n-nodes-base"
LANG = "@n8n/n8n-nodes-langchain"
SERVICE_GROUPS = {
    "Gmail":"gmail gmailtrigger","Slack":"slack slacktrigger","Telegram":"telegram telegramtrigger","Google Sheets":"googlesheets googlesheetstrigger",
    "Google Calendar":"googlecalendar googlecalendartrigger","Google Drive":"googledrive googledrivetrigger","Google Docs":"googledocs",
    "Shopify":"shopify shopifytrigger","Klaviyo":"klaviyo","HubSpot":"hubspot hubspottrigger","Salesforce":"salesforce salesforcetrigger",
    "Airtable":"airtable airtabletrigger","Notion":"notion notiontrigger","Discord":"discord discordtrigger","GitHub":"github githubtrigger",
    "GitLab":"gitlab gitlabtrigger","Jira":"jira jiratrigger","Linear":"linear lineartrigger","Microsoft Outlook":"microsoftoutlook microsoftoutlooktrigger",
    "Microsoft Teams":"microsoftteams microsoftteamstrigger","Microsoft Excel":"microsoftexcel","Microsoft OneDrive":"microsoftonedrive microsoftonedrivetrigger",
    "Dropbox":"dropbox","OneDrive":"onedrive","Todoist":"todoist","Trello":"trello trellotrigger","Twilio":"twilio twiliotrigger",
    "Stripe":"stripe stripetrigger","PayPal":"paypal paypaltrigger","Asana":"asana asanatrigger","WhatsApp":"whatsapp whatsapptrigger",
    "Typeform":"typeform typeformtrigger","Zoom":"zoom","YouTube":"youtube","WordPress":"wordpress","Webflow":"webflow webflowtrigger",
    "Zendesk":"zendesk zendesktrigger","Mailchimp":"mailchimp mailchimptrigger","RSS":"rssfeedread rssfeedreadtrigger",
    "AWS S3":"awss3 s3","PostgreSQL":"postgres postgrestrigger","MySQL":"mysql","MongoDB":"mongodb mongodbtrigger",
    "Redis":"redis redistrigger","Supabase":"supabase","Elasticsearch":"elasticsearch","Snowflake":"snowflake","Microsoft SQL":"microsoftsql",
    "OpenAI":"openai","Gemini":"googlegemini","Ollama":"ollama","Anthropic":"anthropic","Hacker News":"hackernews",
    "LinkedIn":"linkedin","X":"twitter","Facebook":"facebookgraphapi facebooktrigger","Instagram":"instagram",
    "Cal.com":"caltrigger","Calendly":"calendlytrigger","ClickUp":"clickup clickuptrigger","Nextcloud":"nextcloud",
}
AI_GROUPS = {
    "OpenAI":"openai lmchatopenai embeddingsopenai","Gemini":"googlegemini lmchatgooglegemini lmchatgooglevertex embeddingsgooglegemini embeddingsgooglevertex",
    "Anthropic":"anthropic lmachatanthropic lmchatanthropic","Ollama":"ollama lmchatollama lmodellama embeddingsollama",
    "Groq":"lmchatgroq","Mistral":"lmchatmistralcloud embeddingsmistralcloud","Cohere":"lmcohere lmchatcohere embeddingscohere",
    "OpenRouter":"lmchatopenrouter","DeepSeek":"lmchatdeepseek","Hugging Face":"lmopenhuggingface lmhuggingfaceinference",
    "Azure OpenAI":"lmcazopenai lmcazchatopenai lmchatazureopenai embeddingsazureopenai","AWS Bedrock":"lmchatbedrock embeddingsawsbedrock",
    "Pinecone":"vectorstorepinecone vectordbpinecone","Qdrant":"vectorstoreqdrant vectordbqdrant",
    "Weaviate":"vectorstoreweaviate","Supabase":"vectorstoresupabase","PostgreSQL":"vectorstorepgvector memorypostgreschat",
    "Redis":"memoryredischat vectorstoreredis","MongoDB":"vectorstoremongodbatlas memorymongodbchat"
}
NATIVE = {
    "trigger":"manualtrigger scheduletrigger cron errortrigger n8ntrigger executeworkflowtrigger formtrigger n8nformtrigger localfiletrigger",
    "control flow":"if switch merge filter wait noop nooperation stopanderror executeworkflow splitinbatches loopoveritems respondtoform",
    "transformation":"set editfields code function functionitem itemlists splitout aggregate limit sort removeduplicates datetime converttofile extractfromfile renamekeys spreadsheetfile xml markdown html compression crypto compareDatasets",
    "documentation":"stickynote sticky",
    "storage":"readwritefile readbinaryfile writebinaryfile datatable executiondata",
    "action":"form n8nform sendemail",
}
ORCHESTRATION = "agent chainllm chainretrievalqa chainsummarization chainconversation memorybuffer memorybuffersession bufferwindowmemory outputparserstructured outputparserautofixing outputparseritemlist toolworkflow toolcode textsplitterrecursivecharactertextsplitter textsplittercharactertextsplitter documentdefaultdataloader retrievervectorstore toolcalculator informationextractor textclassifier sentimentanalysis"
GENERIC = "httprequest httprequestnode httptool webhook respondtowebhook ftps ftp ssh emailreadimap mqtt mqtttrigger tcpudp graphql".split()
DATABASES = {"PostgreSQL","MySQL","MongoDB","Redis","Supabase","Elasticsearch","Snowflake","Microsoft SQL","Pinecone","Qdrant","Weaviate"}
PROVIDERS = set(AI_GROUPS)-DATABASES
COMMUNICATION = {"Gmail","Slack","Telegram","Discord","Microsoft Teams","Microsoft Outlook","Twilio","WhatsApp"}
def safe_identity(value):
    if not isinstance(value,str) or not re.fullmatch(r"[@A-Za-z0-9._/\-]{1,160}",value):
        return "[unavailable]"
    return value

def _taxonomy_from_namespace(raw):
    raw = safe_identity(raw)
    namespace,_,suffix = raw.rpartition(".")
    suffix = re.sub(r"[^a-z0-9]","",suffix.lower())
    known_namespace = namespace in (BASE,LANG)
    role, identity, name, confidence, flags = "unknown","unknown",None,"unknown",set()
    if not known_namespace:
        if namespace and namespace!="[unavailable]" and (namespace.startswith("@") or "n8n-nodes-" in namespace):
            identity = "community extension with unknown service"
        return {"axis_a":identity,"service":name,"axis_b":role,"flags":[],"axis_d":confidence}
    groups = SERVICE_GROUPS if namespace==BASE else AI_GROUPS
    name = next((service for service,aliases in groups.items() if suffix in aliases.split()),None)
    if name:
        identity,confidence = "verified external service","explicitly mapped"
        role = "trigger" if suffix.endswith("trigger") else "storage" if name in DATABASES else "action"
        if name in DATABASES:
            flags.add("database access")
        if name in PROVIDERS:
            flags.add("AI provider")
        if name in COMMUNICATION:
            flags.add("external communication")
        if name in {"Google Calendar","Cal.com","Calendly"}:
            flags.add("scheduling")
    elif suffix in GENERIC:
        identity,confidence = "generic connectivity","explicitly mapped"
        role = "trigger" if suffix in {"webhook","emailreadimap","mqtttrigger"} else "action"
        flags.add("external communication")
    elif namespace==BASE and any(suffix in aliases.lower().split() for aliases in NATIVE.values()):
        identity,confidence = "native internal operation","explicitly mapped"
        role = next(key for key,aliases in NATIVE.items() if suffix in aliases.lower().split())
        if role=="transformation":
            flags.add("data transformation")
        if role=="control flow":
            flags.add("workflow control")
        if suffix in {"scheduletrigger","cron"}:
            flags.add("scheduling")
        if "form" in suffix or suffix=="manualtrigger":
            flags.add("human interaction")
    elif namespace==LANG and suffix in ORCHESTRATION.split():
        identity,role,confidence = "native internal operation","AI orchestration","explicitly mapped"
        flags.add("AI orchestration")
    elif suffix.endswith("trigger"):
        role,confidence = "trigger","inferred"
    return {"axis_a":identity,"service":name,"axis_b":role,"flags":sorted(flags),"axis_d":confidence}

def workflow_services(types):
    """Deduplicate identified services while leaving node-role data available."""
    return {label["service"] for raw in types if (label:=taxonomy(raw))["service"]}


# Exact identities that need additional role or alias handling.
# Provider, community and protocol inference remains explicitly limited to this map.
_REVIEWED = {
    ("n8n-nodes-base","httpRequestTool"): ("generic connectivity",None,"action",("external communication",)),
    ("n8n-nodes-base","emailSend"): ("generic connectivity",None,"action",("external communication",)),
    ("n8n-nodes-base","googleSheetsTool"): ("verified external service","Google Sheets","action",("data transformation",)),
    ("n8n-nodes-base","googleCalendarTool"): ("verified external service","Google Calendar","action",("scheduling",)),
    ("n8n-nodes-base","gmailTool"): ("verified external service","Gmail","action",("external communication",)),
    ("n8n-nodes-base","airtableTool"): ("verified external service","Airtable","action",()),
    ("n8n-nodes-base","summarize"): ("native internal operation",None,"transformation",("data transformation",)),
    ("n8n-nodes-base","editImage"): ("native internal operation",None,"transformation",("data transformation",)),
    ("n8n-nodes-base","executeCommand"): ("native internal operation",None,"action",()),
    ("@n8n/n8n-nodes-langchain","memoryBufferWindow"): ("native internal operation",None,"AI orchestration",("AI orchestration",)),
    ("@n8n/n8n-nodes-langchain","agentTool"): ("native internal operation",None,"AI orchestration",("AI orchestration",)),
    ("@n8n/n8n-nodes-langchain","toolThink"): ("native internal operation",None,"AI orchestration",("AI orchestration",)),
    ("@n8n/n8n-nodes-langchain","chatTrigger"): ("native internal operation",None,"trigger",("human interaction",)),
    ("@n8n/n8n-nodes-langchain","mcpTrigger"): ("generic connectivity",None,"trigger",("external communication",)),
    ("@n8n/n8n-nodes-langchain","toolHttpRequest"): ("generic connectivity",None,"action",("external communication",)),
    ("@n8n/n8n-nodes-langchain","mcpClientTool"): ("generic connectivity",None,"action",("external communication",)),
}
def taxonomy(raw):
    """Return service identity, execution role, capabilities and evidence basis."""
    namespace,_,suffix=safe_identity(raw).rpartition(".")
    value=_REVIEWED.get((namespace,suffix))
    if value is None:
        return _taxonomy_from_namespace(raw)
    axis,service,role,flags=value
    return {"axis_a":axis,"service":service,"axis_b":role,"flags":list(flags),"axis_d":"supported by metadata"}
