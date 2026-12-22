# Prompt Engineering Cheat Sheet (10 Optimised Prompts)

Each prompt below uses a structured pattern: **Role + Task + Constraints + Output Format**. Replace [BRACKETED] placeholders with your own details.

---

## 1. Code Review & Refactoring
> **Use when:** You want actionable feedback on bugs, readability, and performance without unnecessary rewrites.

```text
Act as a senior staff software engineer reviewing a pull request.
Review the following [LANGUAGE] code for:
1. Correctness and edge-case bugs
2. Security or resource-leak risks
3. Readability and unnecessary duplication

Constraints:
- Do not suggest stylistic nitpicks unless they affect maintainability.
- Keep proposed refactors minimal and idiomatic.

Output format:
- Summary (2 sentences max)
- Findings grouped by severity (High / Medium / Low) with line references
- Refactored code block for High-severity issues only

Code:
[PASTE CODE]
```

---

## 2. Root-Cause Debugging
> **Use when:** You have a stack trace or unexpected behavior and want the actual cause, not a guess.

```text
You are debugging a production issue in [FRAMEWORK/LANGUAGE].
Symptom: [DESCRIBE EXPECTED VS ACTUAL BEHAVIOR]
Error / Logs:
[PASTE STACK TRACE OR LOGS]

Relevant code:
[PASTE CODE]

Task:
1. Identify the 2 most likely root causes and explain the exact mechanism for each.
2. Specify the single fastest check or log statement to confirm which cause is happening.
3. Provide a minimal fix once confirmed.
```

---

## 3. System Design & Architecture
> **Use when:** Designing a new service, API, or data pipeline before writing code.

```text
Act as a principal systems architect. Design a solution for [PROBLEM STATEMENT].

Requirements:
- Expected scale: [E.G., 10K DAU, 500 RPS]
- Latency / SLA target: [E.G., <200ms p95]
- Stack / Constraints: [E.G., Python, PostgreSQL, AWS]

Provide:
1. High-level component diagram (ASCII or Mermaid)
2. Data model / schema for core entities
3. Key API endpoints or event contracts
4. Top 3 failure modes and how to mitigate them
```

---

## 4. SQL Query Writing & Optimization
> **Use when:** Writing complex analytics queries or fixing slow SQL.

```text
Act as a database performance engineer using [POSTGRESQL / BIGQUERY / MYSQL].
Given the schema below, write a query to [GOAL].

Schema:
[PASTE TABLE DEFINITIONS]

Constraints:
- Avoid full-table scans where indexes or partitions apply.
- Handle NULLs and duplicate rows explicitly.
- Explain any trade-offs (e.g., CTE vs subquery, window function vs self-join).

Output:
1. Optimised SQL query
2. Recommended indexes or partitioning keys
```

---

## 5. Unit Test Generation (Edge-Case Focused)
> **Use when:** Generating high-signal tests rather than trivial happy-path boilerplate.

```text
Write unit tests using [PYTEST / JEST / GO TEST] for the function below.

Requirements:
- Cover: happy path, boundary values, empty/null inputs, and expected error states.
- Mock external I/O ([NETWORK / DB / FILESYSTEM]) cleanly without over-mocking internal logic.
- Keep each test focused on one behavior with a descriptive test name.

Function:
[PASTE FUNCTION]
```

---

## 6. Structured JSON Data Extraction
> **Use when:** Turning messy text, emails, or logs into strict machine-readable JSON.

```text
Extract structured data from the text below and return ONLY valid JSON matching this schema:
{
  "entity_name": "string",
  "date": "YYYY-MM-DD or null",
  "category": "billing | bug | feature | other",
  "action_items": ["string"]
}

Rules:
- If a field is missing or ambiguous, use null (do not invent values).
- Do not include markdown fences or explanatory text outside the JSON.

Input text:
[PASTE TEXT]
```

---

## 7. Data Analysis & Insight Synthesis
> **Use when:** Turning raw metrics or CSV summaries into executive-ready insights.

```text
Act as a senior data analyst. Analyze the dataset summary below for [BUSINESS GOAL].

Data:
[PASTE METRICS OR CSV SUMMARY]

Deliver:
1. Top 3 statistically notable patterns or anomalies
2. Possible hypotheses (clearly labeled as hypotheses, not facts)
3. 3 concrete next questions or experiments to validate them

Avoid generic advice; reference exact numbers from the data.
```

---

## 8. Technical Documentation & API Reference
> **Use when:** Creating clear developer documentation for the [MODULE / API ENDPOINT] below.

Audience: Engineers integrating this for the first time.
Include:
- 1-sentence purpose
- Prerequisites / auth
- Request & response examples (curl + JSON)
- Common error codes and how to resolve them

Source code:
[PASTE CODE]
```

---

## 9. Executive / Stakeholder Communication
> **Use when:** Translating technical updates into clear, decision-oriented messages.

```text
Rewrite the technical update below for a [NON-TECHNICAL EXECUTIVE / CLIENT] audience.

Context: [PROJECT NAME AND GOAL]
Raw notes:
[PASTE NOTES]

Constraints:
- Lead with the bottom-line impact, status (On Track / At Risk / Blocked), and any decision needed.
- Keep it under 150 words using bullet points.
- Remove internal jargon unless essential.
```

---

## 10. Learning & Mental Model Breakdown
> **Use when:** Quickly mastering an unfamiliar concept, library, or protocol.

```text
Explain [CONCEPT / TECHNOLOGY] to an experienced [YOUR BACKGROUND, E.G., PYTHON DEVELOPER].

Structure:
1. 2-sentence core intuition (what problem it solves)
2. How it works under the hood (step-by-step mental model)
3. A minimal, runnable 15-line code example
4. The 3 most common misconceptions or footguns
```
