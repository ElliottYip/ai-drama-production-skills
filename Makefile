PYTHON ?= python3

.PHONY: verify
verify:
	$(PYTHON) skills/ai-manjus-production/scripts/validate_skill_family.py --skills-root skills
	set -e; for suite in skills/*/scripts/test_*.py; do "$(PYTHON)" "$$suite"; done
