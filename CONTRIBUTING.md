# Contributing

1. Fork, branch, make the smallest useful change.
2. New skill: `.opencode/skills/<name>/SKILL.md`, frontmatter `name` must match folder, keep under 6000 chars, trigger-focused description.
3. Run: `python3 scripts/skill-linter.py && python3 channels/telegram/test_bot.py && python3 scripts/doctor.py`
4. No secrets, no personal data, no photo in README.
5. Update README skill index + CHANGELOG in same PR.
