# ControlSight Dashboard Results

## Overview

**ControlSight** is a professional IT audit and continuous assurance platform built as a portfolio demonstration project. The interactive Streamlit dashboard provides real-time control testing, exception management, and continuous assurance monitoring for GRC (Governance, Risk, and Compliance) operations.

The dashboard showcases:
- **SQL-based automated control testing** using MySQL
- **Real-time evidence collection** and validation
- **Interactive data visualization** with Plotly charts
- **Dynamic filtering and reporting** capabilities
- **Continuous assurance trends** and historical analysis

---

## Running the Dashboard

### Prerequisites
- MySQL with Sakila database configured
- Conda environment `grc` with Python 3.9+, Streamlit, SQLAlchemy, Pandas, Plotly
- Database connection details in `.env` file

### Launch Command
```bash
cd /home/kelvin/Documents/GRC-ControlSight
conda run -n grc streamlit run app/Home.py
```

The dashboard will be accessible at **http://localhost:8501**

---

## Dashboard Pages

### 1. 🏠 Home - Control Testing Dashboard

**Purpose:** Executive overview of control testing operations and key performance indicators

**Key Features:**
- **Control Summary Metrics** (5 KPI Cards)
  - Total Controls: 4 active controls in the catalog
  - Passed Tests: Count of successful control executions
  - Failed Tests: Count of failed control executions
  - Exceptions Found: Cumulative exceptions across all controls
  - Last Updated: Timestamp of most recent execution

- **Control Effectiveness Metrics**
  - Effectiveness percentage calculated from test results
  - Pass rate across all executed controls
  - Trend indicators showing execution velocity

- **Control Status Distribution** (Pie Chart)
  - Visual breakdown of control test statuses
  - Color-coded: Passed (green), Failed (red), Pending (yellow)
  - Percentage distribution and count per status

- **Exception Trend Analysis** (Line Chart)
  - Historical exception counts over time
  - Shows patterns in control failures
  - Useful for identifying systemic issues or improvement trends

**Use Cases:**
- Audit team lead reviewing daily control execution status
- Compliance officer assessing control environment health
- Portfolio review in security/audit interviews

![Home Dashboard - Control Testing Overview](screenshots/01-home-dashboard.png)
*Home page displaying key metrics (5 KPI cards), control effectiveness percentage, control status distribution pie chart, and historical exception trends.*

---

### 2. 📋 Control Overview

**Purpose:** Detailed control catalog and test status visibility

**Sections:**

#### Control Catalog Table
Displays all configured controls with:
- **Control ID:** Unique identifier (ACCT-001, USER-001, etc.)
- **Control Name:** Human-readable control title
- **Control Objective:** What risk the control mitigates
- **Risk Addressed:** Associated business/technical risk
- **Control Owner:** Responsible party for the control
- **Control Frequency:** How often the control runs (Daily, Monthly, etc.)

**4 Core Controls Implemented:**
1. **ACCT-001**: Account Lifecycle Management
   - Objective: Ensure user account creation/termination compliance
   - Risk: Unauthorized access from inactive accounts
   - Owner: IT Security

2. **USER-001**: User Access Rights Validation
   - Objective: Verify access rights align with job responsibilities
   - Risk: Inappropriate access privileges
   - Owner: Access Management

3. **CHANGE-001**: Change Management Segregation of Duties
   - Objective: Ensure segregation between change request and approval
   - Risk: Unauthorized or unreviewed changes deployed
   - Owner: Change Advisory Board

4. **DATA-001**: Data Export Compliance
   - Objective: Track and validate authorized data exports
   - Risk: Unauthorized data exfiltration
   - Owner: Data Governance

#### Control Test Status Summary
Latest execution results for each control showing:
- **Test Status:** Passed, Failed, or Pending
- **Execution Timestamp:** When the test last ran
- **Records Tested:** Total records evaluated in the test
- **Exceptions Found:** Count of records failing the control
- **Execution Duration:** How long the test took to run

![Control Overview - Catalog & Status](screenshots/02-control-overview.png)
*Control Overview page showing the control catalog with all 4 implemented controls (ACCT-001, USER-001, CHANGE-001, DATA-001) with their objectives, risks, and owners. Test status table below shows latest execution results.*

---

### 3. ⚙️ Control Testing

**Purpose:** Execute controls in real-time and view detailed test results

**Interactive Features:**

#### Run Controls Section
- **Execute All Controls** button to trigger all 4 controls simultaneously
- **Individual Control Execution** buttons for targeted testing
- Real-time progress indicators during execution

#### Test Results Display
For each executed control:
- **Control Name & ID**
- **Test Status:** ✅ Passed, ❌ Failed, ⏳ Pending
- **Execution Details:**
  - Records tested (total rows evaluated)
  - Exceptions found (records failing the control)
  - Pass rate percentage
  - Execution duration in seconds

#### Exception Details Section
- Detailed list of records that failed the control
- Columns vary by control:
  - **ACCT-001:** Account ID, User, Status, Last Login Date
  - **USER-001:** User ID, Role, Current Access Level, Expected Level
  - **CHANGE-001:** Change ID, Requestor, Approver, Status
  - **DATA-001:** Export ID, User, Export Date, Destination

#### Data Export
- **Export Results to CSV** button for each control
- Download exception details for further investigation
- Format: CSV with headers matching the detail columns

**Use Cases:**
- Run controls on-demand during audit engagements
- Validate control changes before deployment
- Generate evidence for compliance demonstrations
- Troubleshoot specific control logic

![Control Testing - Real-Time Execution](screenshots/03-control-testing.png)
*Control Testing page with execute buttons for all controls, displaying test results with status badges, records tested counts, exception findings, and detailed exception data for investigation.*

---

### 4. 🛡️ Exception Management

**Purpose:** Filter, analyze, and manage control exceptions

**Interactive Filtering:**
- **Control Filter:** Select specific control(s) or view all
- **Severity Filter:** View by exception type or risk level
- **Status Filter:** Pending, Investigating, Resolved, Waived
- **Date Range Filter:** Exceptions within selected period
- **Search:** Full-text search across exception details

**Exception Data Grid:**
Displays exceptions matching filter criteria with:
- **Exception ID:** Unique identifier
- **Control Name:** Which control found the exception
- **Description:** Details of the control failure
- **Severity:** High, Medium, Low risk rating
- **Status:** Current investigation/resolution status
- **Finding Date:** When the exception was detected
- **Owner:** Responsible for remediation

**Actionable Features:**
- **Status Updates:** Change exception status as investigation progresses
- **Notes/Comments:** Add investigation findings and remediation steps
- **CSV Export:** Download filtered exception data for reporting

**Analysis Visualizations:**
- **Exceptions by Control** (Bar Chart)
  - Shows which controls have highest exception counts
  - Useful for prioritizing control improvements

- **Exception Severity Distribution** (Pie Chart)
  - Breakdown by risk level
  - Highlights where efforts should focus

**Use Cases:**
- Root cause analysis of control failures
- Tracking remediation efforts and status
- Trend analysis to identify systemic issues
- Audit evidence collection and documentation

![Exception Management - Filtering & Analysis](screenshots/04-exception-management.png)
*Exception Management page with dynamic filters (control, severity, status, date range), exception data grid showing all findings with risk levels, and visualization charts for exceptions by control and severity distribution.*

---

### 5. 📈 Continuous Assurance

**Purpose:** Analyze control effectiveness trends and performance over time

**Dashboard Features:**

#### Execution History & Trends
- **Control Effectiveness Trend** (Line Chart)
  - Shows control pass rate over time
  - Identifies improving or degrading trends
  - Helps validate remediation effectiveness

- **Exception Count Trend** (Line Chart)
  - Historical exception counts per control
  - Demonstrates control stability
  - Tracks improvement initiatives

- **Execution Velocity** (Bar Chart)
  - Number of tests executed per period
  - Shows control testing frequency
  - Validates continuous assurance commitment

#### Control Performance Analytics
- **Average Pass Rate by Control:** Which controls are most effective
- **Average Exception Rate:** Which controls find most issues
- **Average Execution Duration:** Which controls are most efficient

#### Severity Analysis
- **Exceptions by Severity Level** (Stacked Bar Chart)
  - Distribution of High/Medium/Low risk exceptions over time
  - Shows risk profile trends
  - Helps assess control environment maturity

**Key Metrics:**
- Total executions performed (cumulative)
- Average exceptions per execution
- Control effectiveness percentage
- Testing frequency (tests per day/week)

**Use Cases:**
- Demonstrate continuous control monitoring to auditors/regulators
- Track effectiveness of remediation efforts over time
- Identify seasonal or cyclical control issues
- Portfolio evidence of automated continuous assurance capability
- Identify controls needing operational improvements

![Continuous Assurance - Trends & Performance Analysis](screenshots/05-continuous-assurance.png)
*Continuous Assurance page showing control effectiveness trends over time, exception count patterns per control, and historical performance metrics that demonstrate ongoing monitoring and control environment maturity.*

---

### 6. 📄 Evidence Explorer

**Purpose:** Access execution history, workpapers, and audit reports

**Three Tabs:**

#### Execution History Tab
- **Full history table** of all control executions
- Columns: Execution ID, Control, Timestamp, Status, Duration, Tests Run, Exceptions
- **Export execution history to CSV**
- **Filter by date range** to narrow scope
- Useful for audit trail documentation

#### Workpapers Tab
- **Generated workpapers** documenting each control execution
- Formats: 
  - **Text format** (TXT): Narrative workpaper with testing approach
  - **Data format** (CSV): Exception details and test results
- Workpaper contents:
  - Control objective and scope
  - Testing approach and sample size
  - Results summary and pass/fail counts
  - Exception details and risk assessment
  - Auditor sign-off fields

#### Audit Reports Tab
- **Summary audit report** covering all controls
- Report sections:
  - Executive summary of control environment
  - Control-by-control test results
  - Exception summary and risk assessment
  - Recommendations for control improvements
  - Audit team sign-off
- **Export to CSV** for stakeholder distribution
- **Print-ready formatting** for hardcopy audit files

**Use Cases:**
- Document control testing for compliance audits
- Create workpapers for SOX/SOC 2 compliance
- Demonstrate evidence of continuous monitoring
- Provide audit trail for regulatory examinations
- Share results with stakeholders and control owners

![Evidence Explorer - Execution History & Workpapers](screenshots/06-evidence-explorer.png)
*Evidence Explorer page with tabs for execution history (audit trail), generated workpapers (control testing documentation), and audit reports with export capabilities for compliance and regulatory submissions.*

---

## Technical Architecture

### Data Flow
```
MySQL Database (Sakila + GRC Schema)
        ↓
Database Layer (SQLAlchemy ORM)
        ↓
Evidence Collector (Python - SQL execution & data gathering)
        ↓
Data Processing (Pandas - analysis & aggregation)
        ↓
Streamlit Dashboard (Real-time visualization & interaction)
        ↓
User Interface (Plotly charts, Markdown tables, Metrics cards)
```

### Component Modules
- **metrics.py:** UI components for KPI cards, badges, status indicators
- **charts.py:** Plotly visualization functions (pie, bar, line, trend charts)
- **tables.py:** Interactive data display, filtering, CSV export utilities
- **reporting.py:** Workpaper generation, report formatting, evidence export

### Database Schema
- **control_catalog:** Master control definitions
- **assurance_execution:** Test execution records and results
- **control_evidence:** Detailed exception and finding records
- Supporting tables for user accounts, roles, access, and change data

---

## Key Features for Portfolio Demonstration

✅ **Automated Testing:** SQL-based controls execute automatically without manual testing
✅ **Real-time Dashboard:** Interactive Streamlit UI for monitoring and analysis  
✅ **Data Visualization:** Professional Plotly charts showing trends and patterns
✅ **Exception Management:** Structured workflow for findings and remediation
✅ **Continuous Assurance:** Historical trend analysis demonstrating ongoing monitoring
✅ **Evidence Collection:** Automated workpaper and report generation for audits
✅ **Reproducible:** All testing logic documented in SQL and Python code
✅ **Professional UI:** Color-coded status, severity badges, responsive layout
✅ **Export Capabilities:** CSV export for all data views and reports

---

## Portfolio Interview Talking Points

**"ControlSight demonstrates several key GRC engineering competencies:**

1. **SQL Mastery:** Four production-ready controls using complex SQL queries for user access, account lifecycle, change management, and data governance validation.

2. **Python Automation:** Evidence collector pattern pulling data from MySQL, processing with Pandas, and validating against control logic.

3. **Data Visualization:** Plotly integration for compelling trend analysis—showing control effectiveness, exception patterns, and testing velocity over time.

4. **User Experience:** Streamlit dashboard with interactive filtering, real-time execution, and dynamic SQL generation based on user selections.

5. **Audit Methodology:** Proper control testing, exception tracking, remediation workflows, and evidence documentation for compliance audits.

6. **Continuous Assurance:** Historical data collection demonstrating commitment to ongoing monitoring rather than point-in-time testing.

7. **Scalability:** Architecture designed to add new controls without modifying core framework—just add control definition and query to catalog."

---

## Next Steps & Roadmap

**Phase 4 - GitHub Integration (In Progress)**
- Implement CHANGE-001 control using GitHub REST API
- Pull request review segregation-of-duties audit
- GitHub webhook integration for real-time control execution

**Future Enhancements**
- Role-based access control (RBAC) for dashboard
- Control testing scheduling and automation
- Slack/email notifications for high-risk exceptions
- Machine learning for anomaly detection
- Multi-environment support (dev/staging/prod)
- Integration with ticketing systems for remediation tracking

---

## Conclusion

ControlSight exemplifies modern GRC engineering by combining automated control testing, real-time visualization, and continuous assurance in a professional, reproducible portfolio project. The dashboard provides immediate visibility into control execution while the underlying code demonstrates competency in SQL, Python, database design, and cloud-native audit automation.
