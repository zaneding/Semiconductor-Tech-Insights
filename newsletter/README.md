# GitHub-hosted newsletter workflow
Configuration: ../spec.md and ../.agents/skills/semiconductor-newsletter/SKILL.md.
The existing ChatGPT schedule performs research and image generation. GitHub stores editorial configuration and minimal history, not private review drafts. No local computer or LinkedIn session is needed.
History was seeded from known past drafts. Before the next new issue, confirm whether the seed covers all prior issues and provide any missing topics/URLs. Set coverage.confirmed_complete to true only following that confirmation. There is no claim that earlier drafts were published. Keep published_url null until verified.
No executable automation is included yet; agent-side research/validation is the supported fallback. If a Python runner is added later, implement status/search/dry-run/fail against this specification, with safe local isolated output and no publishing.
