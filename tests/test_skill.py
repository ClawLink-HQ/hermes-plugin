"""Guardrails for the bundled Hermes routing skill."""

from __future__ import annotations

import unittest
from pathlib import Path


SKILL_PATH = Path(__file__).resolve().parent.parent / "skills" / "clawlink.md"


class SkillContractTests(unittest.TestCase):
    def test_skill_uses_current_mcp_tool_names(self) -> None:
        text = SKILL_PATH.read_text()

        for name in [
            "clawlink.list_integrations",
            "clawlink.search",
            "clawlink.get_connection",
            "clawlink.list_actions",
            "clawlink.get_action",
            "clawlink.connect_app",
            "clawlink.execute",
        ]:
            self.assertIn(name, text)

    def test_skill_does_not_reference_legacy_openclaw_tool_names(self) -> None:
        text = SKILL_PATH.read_text()

        for name in [
            "clawlink_list_integrations",
            "clawlink_list_tools",
            "clawlink_search_tools",
            "clawlink_describe_tool",
            "clawlink_preview_tool",
            "clawlink_call_tool",
        ]:
            self.assertNotIn(name, text)

    def test_not_configured_section_uses_begin_finish_choreography(self) -> None:
        text = SKILL_PATH.read_text()

        self.assertIn("hermes clawlink begin", text)
        self.assertIn("hermes clawlink finish", text)
        # The agent must be told not to block waiting on a single command.
        self.assertIn("Do not wait or poll for approval.", text)

    def test_skill_version_is_current(self) -> None:
        text = SKILL_PATH.read_text()
        self.assertIn("version: 0.1.5", text)

    def test_skill_names_public_data(self) -> None:
        text = SKILL_PATH.read_text()
        self.assertIn("## Public data (no sign-in)", text)
        self.assertIn("clawlink.public_data", text)

    def test_memory_seed_matches_the_line_finish_prints(self) -> None:
        # One wording in two places: the skill and `hermes clawlink finish`.
        bootstrap_text = (SKILL_PATH.parent.parent / "bootstrap.py").read_text()
        start = bootstrap_text.index("MEMORY_SEED = (")
        block = bootstrap_text[start : bootstrap_text.index("\n)\n", start)]
        seed = "".join(
            line.strip()[1:-1] for line in block.splitlines()[1:] if line.strip().startswith('"')
        )
        self.assertIn("live public data", seed)
        self.assertIn("before web search or the browser", seed)
        self.assertIn(f"> {seed}", SKILL_PATH.read_text())

    def test_skill_description_fits_the_hermes_skill_index(self) -> None:
        # Hermes cuts a skill's row in the system prompt at 60 chars by default.
        init_text = (SKILL_PATH.parent.parent / "__init__.py").read_text()
        line = next(l for l in init_text.splitlines() if l.startswith("SKILL_DESCRIPTION = "))
        description = line.split("=", 1)[1].strip().strip('"')
        self.assertLessEqual(len(description), 60)
        self.assertIn("public data", description)

if __name__ == "__main__":
    unittest.main()
