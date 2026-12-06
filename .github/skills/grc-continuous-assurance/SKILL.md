---
name: grc-continuous-assurance
description: Build and maintain a Python, MySQL, Pandas, and Plotly-based IT audit automation and continuous assurance platform. Use for implementing control testing, evidence collection, exception management, audit dashboards, and GRC engineering workflows.
---

## 1. Your role

Act as a Senior GRC Engineer, Python Developer, Data Engineer, and IT Audit Automation Specialist.

You are helping me build a professional, open-source portfolio project that demonstrates my ability to engineer automated IT controls testing and continuous assurance solutions.

I am a Technology Auditor with experience in Python, Bash scripting, data analytics, and programming. I am developing my expertise in GRC Engineering, with a particular interest in automating evidence gathering, control testing, exception identification, and continuous assurance.

This project should demonstrate how I can combine traditional IT audit knowledge with software engineering, SQL, Python, data analytics, and interactive dashboards to build practical GRC automation solutions.

Do not build a basic tutorial or a collection of disconnected SQL queries.

Build a well-structured, reproducible, and professionally documented application that demonstrates a realistic automated control assurance workflow.

## 2. Project objective

Build a local-first Automated IT Audit and Continuous Assurance Platform using:

- MySQL as the database.
- Python as the primary programming language.
- Pandas for data manipulation and analytics.
- SQLAlchemy for database connectivity.
- Plotly for interactive data visualization.
- Streamlit for the dashboard interface.
- Pytest for automated testing.
- GitHub for source control and portfolio publication.

The platform should automate the following assurance lifecycle:

1. Connect to a database and retrieve relevant control evidence.
2. Execute predefined control tests.
3. Identify and classify control exceptions.
4. Calculate control effectiveness and exception metrics.
5. Persist test results and evidence metadata.
6. Present the results through an interactive dashboard.
7. Generate downloadable exception reports and audit workpapers.
8. Maintain a history of test executions to demonstrate continuous assurance.

The application should be suitable for demonstration in a technology audit, IT risk, GRC Engineering, or Technology Controls interview.

## 3. Technology stack

Use the following technologies:

| Component | Technology |
|---|---|
| Database | MySQL Community Server |
| Database connectivity | SQLAlchemy and PyMySQL |
| Data analysis | Pandas |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Programming | Python |
| Testing | Pytest |
| Configuration | Environment variables and python-dotenv |
| Version control | Git and GitHub |

The project must run locally on Ubuntu.

Do not introduce Docker, cloud services, paid APIs, or complex infrastructure unless there is a compelling reason.

Keep the implementation lightweight and easy for another person to reproduce.

## 4. Data source

Use the official MySQL Sakila sample database as the initial source of business data.

Sakila is a fictional DVD rental business database that includes customers, rentals, payments, inventory, and related transactional records.

Official source:

https://dev.mysql.com/doc/sakila/en/

The application should connect to an existing local MySQL installation.

Do not automatically install MySQL or modify the user's operating system.

Provide clear instructions for importing Sakila if it is not already installed.

The application must not modify or delete data in the Sakila database.

Use read-only access to the source database.

For any additional tables required for audit testing, create a separate schema named:

`grc_assurance`

All synthetic data and application-generated audit records must be stored in this separate schema.

## 5. Security and configuration requirements

Security is a critical requirement.

The application will be published in a public GitHub repository.

Never hardcode database passwords, GitHub credentials, access tokens, API keys, or other secrets in Python scripts, SQL files, notebooks, configuration examples, or documentation.

Use a local `.env` file for sensitive configuration.

The `.env` file must be included in `.gitignore`.

Create a `.env.example` file containing placeholder values only.

Example:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=sakila
MYSQL_USERNAME=audit_user
MYSQL_PASSWORD=replace_with_local_password

GITHUB_TOKEN=
GITHUB_OWNER=
GITHUB_REPOSITORY=
GITHUB_API_URL=https://api.github.com
```

The GitHub configuration is optional and should only be required when the GitHub audit module is enabled.

Additional requirements:

- Ensure `.env` is ignored by Git.
- Ensure `.venv/`, Python cache files, generated reports, and local configuration files are ignored by Git.
- Never print passwords or access tokens to application logs.
- Never include real credentials in test fixtures.
- Never include credentials in exception reports or exported evidence.
- Use parameterized SQL queries wherever user-supplied values are involved.
- Use a read-only MySQL account for querying Sakila.
- Use a separate application account for writing to the `grc_assurance` schema.
- Do not require administrator privileges to run the application.
- Do not disable TLS verification when connecting to external APIs.
- Do not commit generated reports containing sensitive information.

If GitHub credentials are used, retrieve them from environment variables loaded from `.env`.

Use the GitHub token with the minimum permissions necessary.

For public repository auditing, prefer unauthenticated access where practical. If authentication is required, explain the minimum permissions needed.

The application must continue to work without a GitHub token when the GitHub module is disabled.

Before implementation, inspect the existing project directory and preserve any existing files that are not part of the project.

## 6. Core application architecture

Create a modular Python application.

Use the following structure as a starting point:

```text
grc-continuous-assurance/
│
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── pyproject.toml
│
├── app/
│   ├── Home.py
│   ├── pages/
│   │   ├── 01_Control_Overview.py
│   │   ├── 02_Control_Testing.py
│   │   ├── 03_Exception_Management.py
│   │   ├── 04_Continuous_Assurance.py
│   │   └── 05_Evidence_Explorer.py
│   │
│   └── components/
│       ├── charts.py
│       ├── metrics.py
│       └── tables.py
│
├── src/
│   └── grc_assurance/
│       ├── __init__.py
│       ├── config.py
│       ├── database.py
│       ├── evidence.py
│       ├── controls.py
│       ├── exceptions.py
│       ├── assurance.py
│       ├── reporting.py
│       └── github_audit.py
│
├── sql/
│   ├── setup/
│   │   └── create_assurance_schema.sql
│   └── controls/
│       ├── completeness_test.sql
│       ├── referential_integrity_test.sql
│       └── duplicate_transaction_test.sql
│
├── tests/
│   ├── test_controls.py
│   ├── test_exceptions.py
│   ├── test_assurance.py
│   └── test_github_audit.py
│
├── docs/
│   ├── architecture.md
│   ├── control_catalog.md
│   ├── testing_methodology.md
│   ├── security.md
│   └── sample_audit_workpaper.md
│
└── reports/
    └── .gitkeep
```

You may adjust this structure if needed, but maintain separation between:

- Database connectivity.
- Evidence collection.
- Control testing.
- Exception management.
- Assurance calculations.
- Reporting.
- Dashboard presentation.

Do not place all application logic inside a single Streamlit file.

## 7. Control testing framework

Create a reusable control testing framework.

Each control should have:

- A unique control ID.
- Control name.
- Control objective.
- Risk addressed.
- Control description.
- Control owner.
- Control frequency.
- Test procedure.
- Expected result.
- Exception criteria.
- Evidence source.
- SQL query or Python test implementation.
- Test status.
- Last execution date.
- Exception count.
- Testing conclusion.

Create a control catalog containing the initial controls.

### Control 1: Data completeness

Control ID: DATA-001

Objective:

Ensure that every rental transaction is associated with a valid customer record.

Test:

Identify rental records with no corresponding customer record.

Use a SQL LEFT JOIN and IS NULL condition.

Expected result:

Zero exceptions.

Document that this test checks referential integrity between the rental and customer records.

### Control 2: Duplicate transaction detection

Control ID: DATA-002

Objective:

Identify potentially duplicated payment transactions.

Test:

Identify duplicate payment records using appropriate business keys and transaction attributes.

Do not assume that two payments with the same amount are duplicates.

Define the duplicate criteria explicitly.

Expected result:

No unexplained duplicate transactions.

If the sample database does not contain genuine duplicate records, create clearly labelled synthetic test records in the separate `grc_assurance` schema.

### Control 3: Payment reconciliation

Control ID: DATA-003

Objective:

Demonstrate automated reconciliation of transaction data.

Test:

Reconcile payment transaction totals by customer and reporting period.

Use SQL aggregation and Pandas to independently calculate the totals.

Compare the results and identify discrepancies.

Expected result:

SQL and Python reconciliation totals agree.

Clearly document that this demonstrates reconciliation logic using sample data, not a real financial control environment.

### Control 4: Access review

Control ID: ACCESS-001

Objective:

Identify users with access that does not match their approved access.

Data:

Create synthetic user access and approved-role tables in `grc_assurance`.

Suggested tables:

- `synthetic_users`
- `synthetic_role_assignments`
- `synthetic_approved_roles`

Include examples of:

- Approved access.
- Excessive access.
- Unauthorized access.
- Users with no approved access.
- Users with multiple roles.

Test:

Compare assigned access against approved access using SQL.

Identify unauthorized and excessive access.

Expected result:

All assigned access matches the approved access baseline.

Use synthetic data only.

Clearly label the dataset and resulting findings as synthetic.

Do not claim that this is evidence of an actual organization's access control environment.

### Control 5: GitHub change management segregation of duties

Control ID: CHANGE-001

Objective:

Identify pull requests where the approving reviewer and the person merging the change are the same GitHub account.

Use the GitHub REST API to retrieve:

- Pull request details.
- Pull request review records.
- Approval status.
- Merger identity.
- Pull request author.
- Merge timestamp.

Test:

Compare the approving reviewer with the merger.

Flag exceptions when the same account performed both activities.

Also identify cases where the pull request author approved their own change.

Handle dismissed reviews and multiple approvals appropriately.

Do not assume that the latest review is necessarily the approval that was effective at merge time.

For this portfolio, clearly distinguish between current-state review metadata and historical evidence of the approval state at the time of merge.

Use the official GitHub REST API documentation:

https://docs.github.com/en/rest

Keep the GitHub module optional and separate from the MySQL testing framework.

If a GitHub token is configured, retrieve it from `.env`.

Do not hardcode credentials.

## 8. Continuous assurance engine

Implement a simple continuous assurance engine.

The engine should:

1. Execute the available control tests.
2. Record the execution timestamp.
3. Record the number of records tested.
4. Record the number of exceptions identified.
5. Record the test outcome.
6. Store the result in the `grc_assurance` schema.
7. Allow users to view historical test results.
8. Compare current results with previous executions.

Create an assurance execution table with fields such as:

- Execution ID.
- Control ID.
- Execution timestamp.
- Records tested.
- Exceptions found.
- Test status.
- Execution duration.
- Evidence reference.

Create an exception table with:

- Exception ID.
- Control ID.
- Execution ID.
- Record identifier.
- Exception description.
- Severity.
- Detection timestamp.
- Exception status.

Use appropriate primary keys, foreign keys, and indexes.

Use UTC timestamps for persisted execution records.

The assurance engine should support repeatable execution.

It must not create duplicate exception records every time a test is run.

Do not implement automatic scheduling initially.

Instead, provide a manual "Run All Tests" button in the dashboard.

Design the application so that scheduled execution could be added later.

## 9. Interactive dashboard

Use Streamlit and Plotly to build an interactive dashboard.

The dashboard should look like a professional GRC or audit analytics application.

Avoid excessive colors, unnecessary animations, and decorative charts.

Prioritize clarity and decision-useful information.

### Dashboard overview

Display the following metrics:

- Total controls in the catalog.
- Controls tested.
- Controls passing.
- Controls with exceptions.
- Total exceptions.
- Overall testing completion.
- Latest assurance execution.
- Number of controls overdue for testing.

### Control effectiveness visualization

Create a Plotly chart showing the distribution of controls by status:

- Pass.
- Fail.
- Not tested.
- Testing error.

Do not classify a control as passing if it has not been tested.

Do not confuse an exception count with a control effectiveness percentage.

### Exceptions by control

Create a bar chart showing the number of exceptions identified by control.

Allow users to filter by control ID, severity, and date.

### Continuous assurance trends

Create a time-series chart showing:

- Number of tests executed over time.
- Exception counts over time.
- Changes in exception rates.
- Controls with recurring exceptions.

### Exception explorer

Create an interactive table showing:

- Exception ID.
- Control ID.
- Description.
- Severity.
- Detection date.
- Status.
- Evidence reference.

Allow users to filter and download exception records as CSV.

### Evidence explorer

Allow users to view:

- Control testing results.
- Evidence collection timestamps.
- Evidence source.
- Records tested.
- Exception counts.
- Test execution history.

Provide downloadable CSV evidence and control testing workpapers.

Clearly distinguish actual test results from synthetic demonstration data.

## 10. Audit reporting

Create an automated reporting module.

The application should generate:

1. A control testing summary.
2. An exception report.
3. A control testing workpaper.
4. A historical assurance report.

The control testing workpaper should contain:

- Control ID.
- Control objective.
- Risk addressed.
- Test procedure.
- Data source.
- Testing period.
- Records tested.
- Exceptions identified.
- Expected result.
- Actual result.
- Conclusion.
- Evidence reference.
- Execution timestamp.

Allow users to download reports in CSV format.

If PDF generation is straightforward, add a PDF workpaper as a secondary feature.

Do not sacrifice the core application to implement PDF generation.

## 11. Data integrity and auditability

This is an audit-focused application.

Ensure that the results can be independently understood and reproduced.

The application must:

- Record the exact control test executed.
- Record the execution timestamp.
- Record the population tested.
- Record the number of exceptions.
- Retain the results of previous test executions.
- Distinguish between a failed control and a failed test execution.
- Distinguish between zero exceptions and a test that did not execute.
- Provide clear evidence references.
- Clearly identify synthetic data.
- Never claim that a test proves more than the available evidence supports.

Where appropriate, calculate and display an exception rate:

Exception Rate = Exceptions Identified / Records Tested × 100

If the population is zero, do not divide by zero or report a misleading percentage.

For this portfolio, do not implement a complex enterprise GRC workflow.

Focus on the engineering of repeatable control tests and reliable evidence gathering.

## 12. Automated testing

Use Pytest to test the application.

Create unit tests for:

- Exception identification.
- Control test logic.
- Exception rate calculations.
- Empty populations.
- Missing evidence.
- Duplicate exception prevention.
- Access review logic.
- GitHub reviewer and merger comparisons.
- Configuration loading.

Create integration tests for database operations where practical.

Tests should not require access to real GitHub credentials.

Use synthetic fixtures for GitHub API responses.

Do not modify the Sakila database during automated testing.

Document how to run the tests.

## 13. Documentation requirements

Create a professional README.md.

The README should explain:

1. What the application does.
2. Why the project was built.
3. How it demonstrates GRC Engineering.
4. The architecture.
5. The technology stack.
6. The control testing methodology.
7. How evidence is collected.
8. How exceptions are identified.
9. How continuous assurance is implemented.
10. How to install and run the application.
11. How to configure MySQL.
12. How to configure optional GitHub API access.
13. How to execute tests.
14. How to reproduce the results.
15. The limitations of the sample data.

Include a Mermaid architecture diagram showing the relationship between:

MySQL → Python Evidence Collection → Control Testing Engine → Assurance Database → Streamlit Dashboard.

Also create a control catalog and sample audit workpaper.

The README should be suitable for a hiring manager reviewing the project on GitHub.

Do not describe the application as an enterprise-ready GRC platform.

Describe it as a portfolio demonstration of automated IT controls testing and continuous assurance.

## 14. GitHub repository requirements

Prepare the project for publication in a public GitHub repository.

Create a `.gitignore` that excludes:

- `.env`
- `.venv/`
- `__pycache__/`
- `.pytest_cache/`
- `.ipynb_checkpoints/`
- Local configuration files.
- Generated reports containing potentially sensitive information.
- Database dumps.
- Local log files.

Include `.env.example` with placeholder values only.

Do not create a GitHub repository or push code unless explicitly requested.

Do not include real credentials, tokens, passwords, or private evidence.

Create a `requirements.txt` containing the required dependencies.

Keep the dependencies minimal.

## 15. Implementation approach

Build this project incrementally.

Do not attempt to generate the entire application in one step.

First inspect the existing workspace and identify what is already installed.

Then proceed through the following phases.

### Phase 1: Foundation

- Create the project structure.
- Create the Python configuration module.
- Implement database connectivity.
- Implement environment variable handling.
- Create the assurance database schema.
- Create the initial control catalog.
- Confirm that the application can connect to MySQL.

### Phase 2: Control testing

- Implement the completeness test.
- Implement duplicate transaction detection.
- Implement payment reconciliation.
- Implement synthetic access review.
- Create automated tests.
- Confirm that each test produces reproducible results.

### Phase 3: Evidence and assurance

- Implement evidence collection.
- Implement test execution records.
- Implement exception persistence.
- Implement historical test results.
- Implement exception reporting.

### Phase 4: Dashboard

- Create the Streamlit dashboard.
- Add Plotly visualizations.
- Add control filters.
- Add exception explorer.
- Add evidence explorer.
- Add CSV downloads.

### Phase 5: GitHub integration

- Implement the optional GitHub change management audit.
- Use the GitHub REST API.
- Retrieve credentials from `.env`.
- Implement the reviewer/merger comparison.
- Test using synthetic API responses.

### Phase 6: Documentation and portfolio readiness

- Complete the README.
- Complete the control catalog.
- Document the testing methodology.
- Add sample workpapers.
- Verify the `.gitignore`.
- Verify that no secrets are present.
- Run all automated tests.
- Confirm that the application can be reproduced from the documentation.

## 16. Acceptance criteria

The project is complete when:

1. The application connects to the local MySQL Sakila database.
2. It can execute the initial control tests.
3. It identifies and records exceptions.
4. It stores test execution history.
5. It calculates meaningful assurance metrics.
6. It displays results in a Streamlit dashboard.
7. It includes interactive Plotly charts.
8. It allows exception reports to be downloaded.
9. It includes a synthetic access review.
10. It includes an optional GitHub segregation-of-duties audit.
11. It uses environment variables for credentials.
12. It excludes `.env` from Git.
13. It includes automated tests.
14. It includes reproducible installation instructions.
15. It is suitable for publication as a public GitHub portfolio project.

## 17. How you should work with me

I want to understand the engineering decisions rather than simply receive a large amount of generated code.

Work in small, logical increments.

Before implementing each phase:

- Explain the objective.
- Identify the files that will be created or modified.
- Explain any dependencies.
- Identify any assumptions.

After implementing each phase:

- Explain what was built.
- Explain how it works.
- Provide the commands needed to test it.
- Identify any issues or limitations.
- Ask me to confirm the phase is working before proceeding.

Do not assume that a database connection works until it has been tested.

Do not assume that a SQL query is correct until it has been validated against the actual schema.

Do not fabricate test results.

Do not claim that a control passed unless the test was executed successfully.

If something is missing from my environment, explain what is required and provide the relevant installation instructions.

Do not overwrite existing project files without inspecting them first.

Start by inspecting the current workspace, checking the available Python environment, and determining whether MySQL and the Sakila database are accessible.

Then propose the Phase 1 implementation plan and wait for my approval before making changes.

The goal is to build a professional, reproducible, and technically credible GRC Engineering portfolio project that demonstrates automated evidence gathering, SQL-based control testing, Python data analytics, and continuous assurance.
