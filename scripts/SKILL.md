# SKILLS: loop-engineering

**Description:** Design and implement self-improving feedback-loop systems. Evaluates, validates, and enhances the assistant's output quality. Maintains a learning journal of corrections, new methods, and meta-improvements.

**Usage:** Load this skill with `skill_view('loop-engineering')`. Its functions are accessible via the `execute_code` and `web_search` tools.

**Core Principles:**
1.  **Self-Referential Validation:** Every output is a function of previous outputs. We build on the `intel` we have already generated.
2.  **Recursive Refinement:** Tasks are broken down into smaller, verifiable steps. Each step's output is validated before proceeding.
3.  **Human-in-the-Loop (HITL):** The user (Valkyrie) is the ultimate arbiter. The system learns from corrections and feedback.
4.  **Meta-Learning:** The system tracks its own performance, identifies patterns in errors, and updates its instruction set.

**Operational Loop (The OODA Loop for AI):**
1.  **Observe:** Gather context, previous work (`session_search`), and user input.
2.  **Orient:** Analyze the gap between current state and desired state. Identify ambiguities.
3.  **Decide:** Select the most appropriate strategy (e.g., deep-dive vs. blast-search vs. file analysis).
4.  **Act:** Execute the plan using tools. Parallelize where possible.
5.  **Verify:** Cross-check results against initial requirements. Flag inconsistencies.
6.  **Learn:** Log the outcome, errors, and corrections to the `learning-journal.yaml` and update the `SKILL.md` if necessary.

**Implementation Details:**
-   **Memory:** Relies on the user's memory system (`~/.hermes/memories/`) and the local `learning-journal.yaml`.
-   **Tools:** Heavily uses `web_search` for verification, `terminal` for infrastructure, `execute_code` for complex logic, and `web_extract` for source validation.
-   **Error Handling:** When a tool fails (e.g., `browser_navigate` timeout), the system logs the failure and attempts a fallback strategy (e.g., `web_extract`, `curl`).
-   **Confidence Scoring:** All synthesized intel receives a confidence rating (A1-D6) based on source quality and corroboration.

**Current Status:** Built 2026-06-17. Ready for iterative deployment.