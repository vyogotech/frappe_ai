# Copyright (c) 2026, Vyogo and contributors
# For license information, please see license.txt

"""Tests for per-turn model override and attachment forwarding in chat.py."""

import json
from unittest.mock import MagicMock, patch

import frappe
from frappe.tests import IntegrationTestCase

from frappe_ai.api import chat


class TestChatAttachmentsAndModel(IntegrationTestCase):
	def test_sanitize_model_trims_and_rejects_empty(self):
		self.assertIsNone(chat._sanitize_model(None))
		self.assertIsNone(chat._sanitize_model("   "))
		self.assertEqual(chat._sanitize_model("  vyogo-coder-25B  "), "vyogo-coder-25B")

	def test_sanitize_attachments_filters_unsafe_urls_and_parses_json(self):
		raw = json.dumps(
			[
				{
					"name": "invoice.pdf",
					"fileUrl": "/files/invoice.pdf",
					"mimeType": "application/pdf",
					"size": 1024,
				},
				{
					"name": "bad.txt",
					"file_url": "javascript:alert(1)",
					"mime_type": "text/plain",
				},
				{"name": "   "},
			]
		)
		cleaned = chat._sanitize_attachments(raw)
		self.assertEqual(
			cleaned,
			[
				{
					"name": "invoice.pdf",
					"file_url": "/files/invoice.pdf",
					"mime_type": "application/pdf",
					"size": 1024,
				},
				{
					"name": "bad.txt",
					"mime_type": "text/plain",
				},
			],
		)

	def test_relay_forwards_explicit_model_override_and_attachments(self):
		response = MagicMock()
		response.__enter__.return_value = response
		response.iter_lines.return_value = iter(['data: {"type": "done", "tools_called": []}'])
		with (
			patch.object(frappe, "publish_realtime"),
			patch.object(chat.requests, "post", return_value=response) as post,
		):
			chat._stream_to_agent(
				message="Check invoice",
				session_id="sess-attach-1",
				user="Administrator",
				sid="sid",
				agent_url="http://agent.test:8484",
				timeout_seconds=60,
				model="vyogo-coder-25B",
				attachments=[{"name": "inv.pdf", "file_url": "/files/inv.pdf"}],
			)
		payload = post.call_args.kwargs["json"]
		self.assertEqual(payload["context"]["model"], "vyogo-coder-25B")
		self.assertEqual(payload["attachments"], [{"name": "inv.pdf", "file_url": "/files/inv.pdf"}])
