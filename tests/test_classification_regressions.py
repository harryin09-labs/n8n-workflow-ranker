"""Sanitized, synthetic regression cases for the production classifiers."""

import pytest

from analysis.workflow_purpose import describe
from extraction.integration_taxonomy import taxonomy, workflow_services


DESCRIPTION_CASES = [('appointment', 'Book appointments and check calendar availability', 'appointment booking'),
 ('inventory', 'Review dead Shopify inventory on a schedule', 'inventory'),
 ('churn', 'Score Shopify customer churn weekly and send Slack alerts', 'churn / CRM'),
 ('compliance',
  'Scheduled compliance reporting for audit documentation',
  'compliance / security'),
 ('availability', 'Manage Google Calendar availability', 'calendar management'),
 ('reminder', 'Send calendar reminders through Slack', 'calendar management'),
 ('report', 'Send a weekly sales report', 'reporting / analytics'),
 ('multifunction', 'Book appointments and check merchandise inventory', 'abstain'),
 ('empty', '', 'abstain'),
 ('conflicting', 'Track inventory for compliance and security', 'abstain'),
 ('unsupported', 'Schedule Trigger for a new automation', 'abstain'),
 ('boundary', 'Run a scheduleX job without calendar metadata', 'abstain'),
 ('schedule_name', 'Use a scheduled trigger for a daily job', 'abstain'),
 ('unrelated_substring', 'Coordinate a diszoomed background job', 'abstain')]


NODE_CASES = [('n8n-nodes-base.gmail', 'Gmail', 'action', None),
 ('n8n-nodes-base.gmailTrigger', 'Gmail', 'trigger', None),
 ('n8n-nodes-base.slack', 'Slack', 'action', None),
 ('n8n-nodes-base.telegram', 'Telegram', 'action', None),
 ('n8n-nodes-base.googleSheets', 'Google Sheets', 'action', None),
 ('n8n-nodes-base.scheduleTrigger', None, 'trigger', 'scheduling'),
 ('n8n-nodes-base.manualTrigger', None, 'trigger', 'human interaction'),
 ('n8n-nodes-base.if', None, 'control flow', None),
 ('n8n-nodes-base.switch', None, 'control flow', None),
 ('n8n-nodes-base.merge', None, 'control flow', None),
 ('n8n-nodes-base.set', None, 'transformation', 'data transformation'),
 ('n8n-nodes-base.editFields', None, 'transformation', 'data transformation'),
 ('n8n-nodes-base.code', None, 'transformation', 'data transformation'),
 ('n8n-nodes-base.stickyNote', None, 'documentation', None),
 ('n8n-nodes-base.httpRequest', None, 'action', 'external communication'),
 ('n8n-nodes-base.webhook', None, 'trigger', 'external communication'),
 ('n8n-nodes-base.respondToWebhook', None, 'action', 'external communication'),
 ('@n8n/n8n-nodes-langchain.lmChatOpenAi', 'OpenAI', 'action', 'AI provider'),
 ('@n8n/n8n-nodes-langchain.lmChatGoogleGemini', 'Gemini', 'action', 'AI provider'),
 ('@n8n/n8n-nodes-langchain.agent', None, 'AI orchestration', 'AI orchestration'),
 ('n8n-nodes-base.postgres', 'PostgreSQL', 'storage', 'database access'),
 ('@example/n8n-nodes-community.gmail', None, 'unknown', None),
 ('unrecognized.gmail', None, 'unknown', None),
 ('n8n-nodes-base.communitySecretTrigger', None, 'trigger', None)]


TARGETED_CASES = [('no_calendar',
  'Summarize operational health without calendar metadata',
  'monitoring',
  {'abstain', 'monitoring'}),
 ('not_available', 'Calendar is not available for this pipeline', 'abstain', {'abstain'}),
 ('exclude_booking', 'Check order history and exclude booking', 'abstain', {'abstain'}),
 ('without_invented_booking',
  'Run an inventory check without booking appointments',
  'inventory',
  {'inventory'}),
 ('book_real',
  'Book new client appointments using Google Calendar',
  'appointment booking',
  {'appointment booking'}),
 ('reschedule_real',
  'Reschedule medical appointments when a slot changes',
  'appointment booking',
  {'appointment booking'}),
 ('doctor_scheduler',
  'Doctor appointment scheduler with Telegram and Google Sheets',
  'appointment booking',
  {'appointment booking'}),
 ('restaurant_booking',
  'Handle restaurant reservations with an AI assistant',
  'appointment booking',
  {'appointment booking'}),
 ('service_booking',
  'Automate service booking and payment with WhatsApp',
  'appointment booking',
  {'appointment booking'}),
 ('reminder',
  'Send Google Calendar reminders through Slack',
  'calendar management',
  {'calendar management'}),
 ('availability',
  'Check calendar availability for a team',
  'calendar management',
  {'calendar management'}),
 ('confirmation_email',
  'Send Sharetribe booking confirmation emails with calendar invites via Gmail',
  'email automation',
  {'email automation'}),
 ('inventory_monitor',
  'Scheduled Shopify inventory checks and CSV alerts',
  'inventory',
  {'inventory'}),
 ('churn',
  'Score Shopify customer churn risk and sync results to Klaviyo',
  'churn / CRM',
  {'churn / CRM'}),
 ('compliance',
  'Scheduled compliance reporting for audit documentation',
  'compliance / security',
  {'compliance / security'}),
 ('crm_sync',
  'Sync NetSuite customers to Salesforce accounts and contacts',
  'data synchronization',
  {'data synchronization'}),
 ('crm_monitor',
  'Monitor and alert stalled deals in Zoho CRM with Gemini AI',
  'monitoring',
  {'monitoring'}),
 ('report', 'Send a weekly sales report', 'reporting / analytics', {'reporting / analytics'}),
 ('schedule_only', 'Schedule a background routine', 'abstain', {'abstain'}),
 ('mention_without_action', 'Existing calendar and Slack', 'abstain', {'abstain'}),
 ('weak_crm', 'Create an integration for Salesforce', 'abstain', {'abstain'}),
 ('calendar_analytics_ambiguity',
  'Google Calendar automated notifications with email, SMS and analytics dashboard',
  'abstain',
  {'abstain', 'reporting / analytics'}),
 ('keyword_collision', 'ScheduleX uses a diszoomed routine', 'abstain', {'abstain'}),
 ('conflicting', 'Book client appointments and audit compliance', 'abstain', {'abstain'}),
 ('appointment_voice_reminder',
  'Automated voice appointment reminders through Google Calendar and Gmail',
  'calendar management',
  {'calendar management'}),
 ('actual_booking_with_reminder',
  'Book client appointments and send calendar reminders',
  'appointment booking',
  {'appointment booking'}),
 ('payment_reminder_conflict',
  'Send payment check due-date reminders with Google Calendar and Telegram',
  'abstain',
  {'abstain'}),
 ('digest_delivery',
  'Send a daily stock movers and news email digest via Google Sheets and Gmail',
  'reporting / analytics',
  {'reporting / analytics'}),
 ('digest_ai_delivery',
  'Send a daily AI news RSS digest with GPT and Gmail',
  'reporting / analytics',
  {'reporting / analytics'}),
 ('competing_crm_sync',
  'Vet new Shopify leads with validation and sync qualified contacts to HubSpot',
  'abstain',
  {'abstain'})]



@pytest.mark.parametrize(("case", "title", "expected"), DESCRIPTION_CASES,
                         ids=[row[0] for row in DESCRIPTION_CASES])
def test_original_description_challenge(case, title, expected):
    decision = describe(title, "", ("schedule",), ())
    assert decision["category"] == expected, case
    assert decision["triggers"] == ["schedule"]


@pytest.mark.parametrize(("node_type", "service", "role", "flag"), NODE_CASES,
                         ids=[row[0] for row in NODE_CASES])
def test_original_taxonomy_challenge(node_type, service, role, flag):
    decision = taxonomy(node_type)
    assert (decision["service"], decision["axis_b"]) == (service, role)
    if flag:
        assert flag in decision["flags"]


@pytest.mark.parametrize(("case", "title", "expected", "allowed"), TARGETED_CASES,
                         ids=[row[0] for row in TARGETED_CASES])
def test_targeted_description_challenge(case, title, expected, allowed):
    decision = describe(title, "", ("native scheduling",), ())
    assert decision["category"] in allowed, (case, expected, decision["category"])
    assert decision["triggers"] == ["native scheduling"]
    if decision["category"] == "abstain":
        assert decision["action"] is None


def test_taxonomy_deduplicates_service_roles():
    label = taxonomy("n8n-nodes-base.gmailTrigger")
    assert (label["service"], label["axis_b"]) == ("Gmail", "trigger")
    assert workflow_services(["n8n-nodes-base.gmail", "n8n-nodes-base.gmailTrigger"]) == {"Gmail"}
    assert workflow_services([
        "n8n-nodes-base.gmail",
        "n8n-nodes-base.gmailTrigger",
        "n8n-nodes-base.gmail",
        "@n8n/n8n-nodes-langchain.lmChatOpenAi",
        "n8n-nodes-base.openAi",
    ]) == {"Gmail", "OpenAI"}


def test_taxonomy_keeps_generic_and_unknown_separate():
    assert taxonomy("n8n-nodes-base.httpRequest")["axis_a"] == "generic connectivity"
    label = taxonomy("unknown.skill.gmail")
    assert label["axis_d"] == "unknown"
    assert label["service"] is None


def test_taxonomy_distinguishes_ai_orchestration_from_providers():
    agent = taxonomy("@n8n/n8n-nodes-langchain.agent")
    assert "AI orchestration" in agent["flags"]
    assert agent["service"] is None
    assert "AI provider" in taxonomy("@n8n/n8n-nodes-langchain.lmChatOpenAi")["flags"]
