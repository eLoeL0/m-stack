---
name: teamwork
description: Run a multi-track build, audit or research task with native Codex workers, isolated file ownership and a lead who verifies the combined result. Invoke as $teamwork or /teamwork.
---

# Teamwork for Codex

Keep the session model and its reasoning effort as lead. Take the requirements, design decisions and final acceptance yourself. For a small change without independent tracks, do it directly.

Before using Figma or doing UI work, read `/Users/martinhatlas/.agents/figma-links.md` in full. Follow its access order and review every page. Use **Ardia CLI** for browser access to Figma. Include this rule in relevant worker briefs.

1. Read the project instructions and the approved scope. Use an isolated integration worktree when project rules call for one. Record the request, baseline and known failures in the project's ignored teamwork run directory. Map every deliverable, including tests, to one owner.
2. Break independent work into batches within the available worker slots. Give each worker explicit file ownership, an absolute project path, read/search boundaries, shared interfaces, required checks and a concrete definition of done. Keep shared writers sequential. Keep operational credentials and customer records out of briefs.
3. Use native Codex collaboration. Discover available models and efforts. Select explicitly with a fresh context when supported. Use a lower-cost worker for bounded work with decisive checks, raise reasoning effort for integration or concurrency, and reserve stronger reviewers for costly mistakes. Reuse recent, relevant primary evidence across a batch. Record uncertainties about exact cost or benchmark comparability. Never silently change provider.
4. Use the research and design phases when requirements are open. An approved plan and verified prior findings carry forward. Record consequential decisions before receiving worker verdicts. Read worker findings, inspect their diffs, settle interface disagreements and correct omissions.
5. Give a fresh reviewer the original requirements, combined diff, specific failure modes and verification results. Ask for severity, evidence and a proposed correction. The lead decides each finding, records the disposition and verifies fixes.
6. Run the applicable combined gates personally. Use the shared Docker lock in eVisitor; exercise synthetic data in a throwaway database. Use project shipping and authorization rules. A passing mock test, a landed commit and a successful production transaction are distinct outcomes.
7. Before closing, compare the result to the original request, inspect all worker and shell results, and record test commands, exit codes, unresolved items and where the user can test it. Keep only intended deliverables in the commit.
