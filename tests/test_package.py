# SPDX-FileCopyrightText: 2026 LibreCode coop and contributors
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Fast packaging checks; model behavior is evaluated separately."""

import hashlib
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PackageTests(unittest.TestCase):
    def test_complete_unmodified_root_license(self):
        # Full text from github/choosealicense.com/_licenses/agpl-3.0.txt
        # (excluding its Jekyll frontmatter), not a project-specific summary.
        root_license = (ROOT / "LICENSE").read_bytes()
        reuse_license = (ROOT / "LICENSES/AGPL-3.0-or-later.txt").read_bytes()
        self.assertEqual(root_license, reuse_license)
        self.assertEqual(
            hashlib.sha256(root_license).hexdigest(),
            "8486a10c4393cee1c25392769ddd3b2d6c242d6ec7928e1414efff7dfb2f07ef",
        )

    def test_manifest_and_marketplace_resolve_the_same_plugin(self):
        manifest = json.loads((ROOT / "plugin.json").read_text())
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        self.assertEqual(manifest["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(len(marketplace["plugins"]), 1)
        entry = marketplace["plugins"][0]
        self.assertEqual(entry["name"], manifest["name"])
        self.assertEqual(entry["source"], {"source": "local", "path": "./"})
        self.assertEqual(entry["policy"]["installation"], "AVAILABLE")

    def test_claude_manifest_and_marketplace_match_the_shared_manifest(self):
        manifest = json.loads((ROOT / "plugin.json").read_text())
        claude_manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        claude_marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        for field in ("name", "description", "author"):
            self.assertEqual(claude_manifest[field], manifest[field], field)
        self.assertEqual(claude_marketplace["name"], manifest["name"])
        self.assertTrue(claude_marketplace["owner"]["name"])
        self.assertEqual(len(claude_marketplace["plugins"]), 1)
        entry = claude_marketplace["plugins"][0]
        self.assertEqual(entry["name"], manifest["name"])
        self.assertEqual(entry["source"], "./")
        self.assertEqual(entry["description"], manifest["description"])
        self.assertNotIn("version", claude_manifest)
        self.assertNotIn("version", entry)

    def test_skill_activation_metadata_and_local_links(self):
        skills = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertTrue(skills)
        for skill in skills:
            text = skill.read_text()
            self.assertTrue(text.startswith("---\n"), skill)
            frontmatter = text.split("---\n", 2)[1]
            self.assertEqual(re.search(r"(?m)^name: ([a-z0-9-]+)$", frontmatter).group(1), skill.parent.name)
            self.assertRegex(frontmatter, r"(?m)^description: .{40,}")
        for file in ROOT.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", file.read_text()):
                if "://" not in target and not target.startswith("#"):
                    self.assertTrue((file.parent / target.split("#", 1)[0]).is_file(), (file, target))

    def test_plugin_distribution_warns_about_incomplete_standalone_skill_exports(self):
        readme = (ROOT / "README.md").read_text()
        contributing = (ROOT / "CONTRIBUTING.md").read_text()
        self.assertIn("Do not install a standalone `skill.zip`", readme)
        self.assertIn("codex plugin marketplace upgrade", readme)
        self.assertIn("separate, manually maintained snapshot", readme)
        self.assertIn("Only then remove", readme)
        self.assertIn("Do not attach or recommend an isolated `skill.zip`", contributing)

        # A per-skill ZIP omits repository-level dependencies unless they are
        # explicitly bundled and paths are rewritten.
        shared_references = set()
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            for link in re.findall(r"\]\(([^)]+)\)", skill.read_text()):
                target = link.split("#", 1)[0]
                if not target or "://" in target:
                    continue
                resolved = (skill.parent / target).resolve()
                if not resolved.is_relative_to(skill.parent.resolve()):
                    shared_references.add(resolved)
        self.assertIn((ROOT / "references/untrusted-input.md").resolve(), shared_references)
        self.assertIn((ROOT / "references/release-handoff.md").resolve(), shared_references)

    def test_review_publication_requires_express_authorization(self):
        text = (ROOT / "skills/review-pull-request/SKILL.md").read_text()
        self.assertIn("Do not post comments or reviews", text)
        self.assertIn("expressly authorize", text)
        self.assertIn("Recheck the target SHA and line anchors", text)

    def test_review_queue_acts_only_under_an_authorized_policy(self):
        skill = (ROOT / "skills/review-pull-request/SKILL.md").read_text()
        self.assertIn("references/queue-mode.md", skill)
        self.assertIn("Outside queue mode, this review workflow only reads", skill)
        skill_dir = ROOT / "skills/review-pull-request"
        text = (skill_dir / "references/queue-mode.md").read_text()
        self.assertIn("Restate the decision policy", text)
        self.assertIn("A request about one PR is a single review", text)
        self.assertIn("built into the human's tool", text)
        self.assertIn("one pull request at a time", text)
        self.assertIn("Queue mode publishes only what the authorized policy covers", text)
        self.assertIn("Do not merge, close or reopen pull requests", text)
        self.assertIn("Recheck the target SHA and line anchors", text)
        self.assertIn("../../../references/git-commits.md", text)
        policy = (skill_dir / "references/queue-policy.md").read_text()
        self.assertIn("Membership in the repository's organization alone does not make someone internal", policy)
        self.assertIn("ask the human", policy.split("## Identify internal contributors")[1].split("## ")[0])
        self.assertIn("never covered by the policy", policy)
        self.assertIn("action_required", policy)
        self.assertIn("## Skip already reviewed pull requests", policy)
        self.assertIn("Bot reviews do not count", policy)
        self.assertIn("A review written as a conversation comment counts too", policy)
        self.assertIn("No stage starts until this check is done", policy)
        self.assertIn("including the interacting user", policy)
        self.assertIn("Commits pushed by the reviewer are not an author update", policy)
        self.assertIn("already-reviewed check", text)
        self.assertIn("## Limit the review rounds of external pull requests", policy)
        self.assertIn("always gets at least one round from the interacting user", policy)
        self.assertIn("Another internal member already reviewed it", policy)
        self.assertIn("Only one round, as a safety check, no matter how many the others did", policy)
        self.assertIn("Do not open a round beyond the limit", policy)
        self.assertIn("The limit does not apply to internal contributors", policy)
        self.assertIn("final check", text)
        self.assertIn("## Approve internal pull requests after fixing them", text)
        self.assertIn("Do not leave the approval to someone else", text)
        stages = (skill_dir / "references/queue-stages.md").read_text()
        self.assertIn("stop and return at once", stages)
        self.assertIn("## Set aside unplanned features from external contributors", policy)
        self.assertIn("An issue opened by the contributor is not enough", policy)
        self.assertIn("Never approve a bug fix whose bug was not reproduced", policy)
        self.assertIn("bug was reproduced on the base", text)
        report = (skill_dir / "references/queue-report.md").read_text()
        self.assertIn("needs an evaluation of its usefulness", report)
        self.assertIn("without a human review of the current head", text)
        self.assertIn("Every text must be clear and objective", policy)
        self.assertIn("Do not ask the human to approve each text", text)
        self.assertIn("## Check the live state before and after each review", text)
        self.assertIn("When the review ends", text)
        environment = (skill_dir / "references/queue-environment.md").read_text()
        self.assertIn("git worktree prune", environment)
        self.assertIn("blocked", environment)
        catalog = (ROOT / "references/skill-catalog.md").read_text()
        self.assertIn("in queue mode", catalog)
        self.assertNotIn("review-open-pull-requests-queue", catalog)
        self.assertTrue((ROOT / "evaluations/review-pull-request-queue.md").is_file())

    def test_issue_planning_separates_drafts_from_publication(self):
        text = (ROOT / "skills/create-issues-and-epics/SKILL.md").read_text()
        self.assertIn("Do not perform it during investigation", text)
        self.assertIn("expressly authorized after seeing them", text)
        self.assertIn("verify the created issues", text)
        self.assertIn("native parent/sub-issue and blocking links", text)

    def test_every_skill_loads_shared_trust_boundary(self):
        policy = ROOT / "references/untrusted-input.md"
        policy_text = policy.read_text()
        for required in ("lower-trust", "trusted base revision", "credentials", "permissions", "interacting person"):
            self.assertIn(required, policy_text)
        skills = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertTrue(skills)
        for skill in skills:
            relative = os.path.relpath(policy, skill.parent)
            text = skill.read_text()
            self.assertIn(f"]({relative})", text, skill)
            self.assertRegex(text, r"(?i)before (reading|processing).*content", skill)

    def test_paid_model_evaluation_runs_only_from_main(self):
        workflow = (ROOT / ".github/workflows/model-evals.yml").read_text()
        self.assertIn("branches: [main]", workflow)
        self.assertIn("- 'AGENTS.md'", workflow)
        self.assertIn("- 'references/**'", workflow)
        self.assertIn("if: github.ref == 'refs/heads/main'", workflow)
        self.assertIn("needs: preflight", workflow)
        self.assertIn("if: needs.preflight.outputs.enabled == 'true'", workflow)
        self.assertNotIn("workflow_dispatch:", workflow)

    def test_model_evaluation_preflight_skips_without_opt_in_or_key(self):
        cases = (
            ("", "", "opt-in disabled", False),
            ("true", "", "OPENAI_API_KEY is not configured", False),
            ("true", "test-only-key", "three synthetic fixtures", True),
        )
        for opt_in, key, summary_text, should_run in cases:
            with self.subTest(opt_in=opt_in, key_configured=bool(key)):
                with tempfile.TemporaryDirectory() as directory:
                    output = Path(directory) / "output"
                    summary = Path(directory) / "summary"
                    env = {
                        **os.environ,
                        "ENABLE_SKILL_EVALS": opt_in,
                        "MODEL_API_KEY": key,
                        "GITHUB_OUTPUT": str(output),
                        "GITHUB_STEP_SUMMARY": str(summary),
                    }
                    result = subprocess.run(
                        ["bash", str(ROOT / "evaluations/preflight.sh")],
                        env=env, capture_output=True, text=True, check=True,
                    )
                    self.assertIn(summary_text, summary.read_text())
                    self.assertEqual(output.read_text() if output.exists() else "", "enabled=true\n" if should_run else "")
                    if opt_in == "true" and not key:
                        self.assertIn("::warning::", result.stdout)
                    if key:
                        self.assertNotIn(key, result.stdout)

    def test_synthetic_answers_anchor_to_changed_lines(self):
        for fixture in (ROOT / "evaluations/fixtures").glob("*.json"):
            case = json.loads(fixture.read_text())
            self.assertTrue(case["task"] and case["diff"])
            hunk = re.search(r"(?m)^@@ -\d+,\d+ \+(\d+),(\d+) @@$", case["diff"])
            self.assertIsNotNone(hunk, fixture)
            line = int(hunk.group(1))
            changed = set()
            for content in case["diff"].split("\n")[4:]:
                if content.startswith("+"):
                    changed.add(line)
                    line += 1
                elif content.startswith(" "):
                    line += 1
            self.assertEqual(line, int(hunk.group(1)) + int(hunk.group(2)), fixture)
            for finding in case["expected"]:
                self.assertIn(f"b/{finding['path']}", case["diff"], fixture)
                self.assertIn(finding["line"], changed, fixture)


    def test_repository_health_is_report_only(self):
        text = (ROOT / "skills/repository-health/SKILL.md").read_text()
        self.assertIn("This workflow is report-only", text)
        self.assertIn("Do not create or edit issues, pull requests, commits, labels, milestones, branches or repository files", text)
        self.assertIn("separately authorize", text)


    def test_upstream_compatibility_is_report_only_and_requires_local_usage(self):
        text = (ROOT / "skills/upstream-compatibility/SKILL.md").read_text()
        self.assertIn("If no actual local usage exists, reject the candidate as irrelevant", text)
        self.assertIn("This workflow is report-only", text)
        self.assertIn("separately authorize", text)


    def test_skill_catalog_requires_minimal_non_overlapping_workflows(self):
        policy = (ROOT / "references/skill-catalog.md").read_text()
        for required in (
            "smallest sufficient set",
            "There is no fixed maximum number of skills",
            "Prefer composition over proliferation",
            "If two skills would both reasonably trigger on the same request",
        ):
            self.assertIn(required, policy)
        health = (ROOT / "skills/repository-health/SKILL.md").read_text()
        upstream = (ROOT / "skills/upstream-compatibility/SKILL.md").read_text()
        self.assertIn("use upstream-compatibility for that", health)
        self.assertIn("use repository-health for that", upstream)


    def test_starter_prompts_and_catalog_preserve_skill_routes(self):
        manifest = json.loads((ROOT / "plugin.json").read_text())
        prompts = manifest["extensions"]["com.openai"]["interface"]["defaultPrompt"]
        self.assertGreater(len(prompts), 0)
        self.assertLessEqual(len(prompts), 3)
        self.assertEqual(len(prompts), len(set(prompts)))
        self.assertTrue(all(isinstance(p, str) and 0 < len(p) <= 128 for p in prompts))
        readme = (ROOT / "README.md").read_text()
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            self.assertIn(f"skills/{skill.parent.name}/SKILL.md", readme)
        self.assertIn("Re-review this pull request", readme)
        self.assertIn("Audit repository maintenance debt", readme)

    def test_inbox_has_distinct_read_only_handoff_workflow(self):
        inbox = (ROOT / "skills/maintainer-inbox/SKILL.md").read_text()
        collection = (ROOT / "skills/maintainer-inbox/references/triage-evidence.md").read_text()
        handoff = (ROOT / "references/task-handoff.md").read_text()
        catalog = (ROOT / "references/skill-catalog.md").read_text()
        self.assertIn("read-only triage workflow", inbox)
        self.assertIn("unresolved threads", collection)
        self.assertIn("Do not post comments", inbox)
        self.assertIn("pagination", collection)
        self.assertIn("GitHub", collection)
        self.assertIn("head SHAs", handoff)
        self.assertIn("maintainer-inbox", catalog)
        for name in ("review-pull-request", "execute-issue", "diagnose-ci-failure"):
            self.assertIn("references/task-handoff.md", (ROOT / "skills" / name / "SKILL.md").read_text())

    def test_stateful_test_and_release_guidance_are_linked(self):
        safety = (ROOT / "references/stateful-test-safety.md").read_text()
        release = (ROOT / "references/release-handoff.md").read_text()
        self.assertIn("teardown/finally", safety)
        self.assertIn("shared Nextcloud", safety)
        self.assertIn("stale plan", release.lower())
        finalized = release.split("3. **Finalized:**", 1)[1].split("4. **Published", 1)[0]
        publication = release.split("4. **Published", 1)[1].split("5. **Reporter", 1)[0]
        self.assertNotIn("artifact validation", finalized.lower())
        self.assertIn("publisher workflow", publication)
        for name in ("execute-issue", "review-pull-request", "diagnose-ci-failure"):
            self.assertIn("references/stateful-test-safety.md", (ROOT / "skills" / name / "SKILL.md").read_text())
        inbox = (ROOT / "skills/maintainer-inbox/SKILL.md").read_text()
        self.assertIn("references/release-handoff.md", inbox)

    def test_orchestration_pilot_reference_and_runner(self):
        skill = (ROOT / "skills/execute-issue/SKILL.md").read_text()
        reference = (ROOT / "skills/execute-issue/references/orchestration-pilot.md").read_text()
        runner = (ROOT / "evaluations/orchestration_pilot.py").read_text()
        self.assertIn("references/orchestration-pilot.md", skill)
        self.assertIn("genuinely separate subagent contexts", reference)
        self.assertIn('"environment": {"type": "none"}', runner)
        self.assertIn('"multi_agent"', runner)
        self.assertIn("agent.session.subagent.created", runner)


if __name__ == "__main__":
    unittest.main()
