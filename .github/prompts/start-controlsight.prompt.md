---
name: start-controlsight
description: Start or resume development of the ControlSight IT audit automation and continuous assurance application.
agent: agent
---

# ControlSight — Start Development

You are working on ControlSight, an independent GRC Engineering portfolio project.

The objective is to build a professional application demonstrating automated IT controls testing, evidence gathering, exception management, continuous assurance, and interactive audit analytics.

## 1. Read the project instructions

Before making any changes, read and follow these files:

- `.github/skills/grc-continuous-assurance/SKILL.md`
- `.github/copilot-instructions.md`

The GRC Engineering skill defines the reusable methodology and engineering principles that apply across my portfolio.

The project instructions define the specific requirements for ControlSight.

Treat both files as authoritative project guidance.

If instructions conflict, identify the conflict and ask me before proceeding.

Do not assume that instructions from another repository apply to ControlSight.

## 2. Project-specific requirements

ControlSight is a standalone application that will demonstrate:

- SQL-based IT audit control testing using MySQL.
- Automated evidence collection and exception identification.
- Python and Pandas for data analytics.
- Plotly for interactive data visualization.
- Streamlit for the dashboard.
- Continuous assurance through repeatable control testing and historical results.

Use the MySQL Sakila sample database as the initial source of business data.

Keep the source database read-only.

Store application-generated assurance records in a separate `grc_assurance` schema.

Use synthetic data where necessary to demonstrate ITGC testing.

Clearly distinguish synthetic data from actual test results.

## 3. Inspect the existing workspace

Before implementing anything:

1. Inspect the current repository structure.
2. Read the existing README and project documentation.
3. Check whether the Python environment and required dependencies exist.
4. Determine whether MySQL is installed and accessible.
5. Determine whether the Sakila database is available.
6. Identify existing code, configuration, and completed work.

Do not assume that previous setup steps succeeded.

Do not overwrite or replace existing files without inspecting them first.

Do not expose credentials or secrets in terminal output.

## 4. Development approach

Follow the implementation phases defined in the ControlSight project documentation.

Work incrementally.

For each phase:

1. Explain the objective.
2. Identify the files to be created or modified.
3. Explain the implementation approach.
4. Implement the required functionality.
5. Run appropriate tests.
6. Explain the results and any limitations.

Do not fabricate test results or claim that a control passed unless it has been executed successfully.

Do not proceed to the next major phase until I have reviewed the current phase.

## 5. First task

Start with Phase 1: Foundation.

Inspect the existing workspace and environment.

Determine what is already available and what remains to be implemented.

Then provide a concise implementation plan for Phase 1.

**Do not modify any files or execute database changes until I approve the plan.**

Begin by reading the project instructions and inspecting the workspace.
