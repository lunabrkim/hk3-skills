# HK3.0 colloquium skills

- This repository is public. Maintain only reusable code, instructions, approved public template assets, and fictional fixtures.
- Never commit, push, attach to public PRs/issues, or publish unpublished manuscripts, personal information, real event configuration, private sharing URLs, photos, or generated event artifacts. Do not change external sharing permissions. Use a separate private task directory outside every Git checkout, and only process files authorized by their owners.
- For event-production requests read the matching `.agents/skills/*/SKILL.md`; do not reuse past event information. If a mobile UI cannot select a repo-local skill, reading its SKILL.md by path is sufficient.
- Environment setup: `bash scripts/setup-cloud.sh` (Linux, dependency installation stage); use `.venv/bin/python` for scripts. If installed dependencies are present, any compatible Python works. Test with `python scripts/smoke_test.py` or `.venv/bin/python scripts/smoke_test.py`.
- For a production task, never create a commit or PR: return the private result files through the task interface when available, otherwise explain how to retrieve them privately. Use separate tasks for changes to reusable code, and inspect the exact staged file list and diff before publishing code changes.
- Preserve existing approved poster assets, booklet pagination, and QR decoding checks. Review PDF rendering and text/links; do not claim a real link is accessible based on QR decoding alone.
