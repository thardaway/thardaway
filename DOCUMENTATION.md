# Requirements Information Risk Management (RIRM) Dashboard

## Overview

The RIRM Dashboard is a comprehensive Databricks Dash application designed to manage and visualize compliance requirements across multiple regulatory frameworks (FRC, SOC2, and PCI). The application integrates with Databricks Genie to provide AI-powered assistance and insights.

## Features

### 1. Requirements Search (RIRM-21, RIRM-25, RIRM-26)
- **Searchable Table**: Full-text search across all requirement fields
- **Advanced Filtering**: Filter by program, application, control type
- **Detailed View**: Click on any requirement to see complete details
- **Export Capability**: Export filtered results to Excel

**Location**: `components/search_table.py`

### 2. Requirement Convergence Dashboard (RIRM-22)
- **Overlap Matrix**: Visual heatmap showing control overlaps between programs
- **Convergence Metrics**: Statistics on shared vs unique controls
- **Program Comparison**: Side-by-side comparison of any two programs
- **Shared Requirements Table**: Detailed list of controls appearing in multiple programs

**Location**: `components/convergence_dashboard.py`

### 3. AI Assistant with Databricks Genie (RIRM-23, RIRM-27)
- **Natural Language Queries**: Ask questions about compliance requirements
- **Suggested Questions**: Pre-built queries for common questions
- **Educational Content**: Learn about each compliance program
- **Context-Aware Responses**: Genie understands your compliance domain

**Location**: `components/genie_chat.py`

### 4. Compliance Program Education (RIRM-23, RIRM-27)
- **Program Overviews**: Detailed information on FRC, SOC2, and PCI
- **Importance Explanation**: "Why it matters" content for each program
- **Key Controls**: List of primary control areas for each program
- **Quick Facts**: Essential information at a glance

**Location**: `components/education_panel.py`

### 5. Data Issue Reporting (RIRM-24)
- **Issue Submission Form**: Report data inaccuracies or concerns
- **Categorization**: Multiple issue types for proper routing
- **Priority Levels**: Mark urgency of issues
- **FAQs**: Common questions about data quality

**Location**: `components/issue_reporter.py`

### 6. AI Observability Dashboard (RIRM-28)
- **Interaction Logging**: Track all AI queries and responses
- **Analytics Dashboard**: Visualize usage patterns
- **Error Monitoring**: Identify and review failed queries
- **Export for Fine-Tuning**: Export logs for model improvement

**Location**: `components/ai_observability.py`

## Architecture

### Project Structure
```
thardaway/
├── app.py                          # Main Dash application
├── config.py                       # Configuration settings
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── components/                     # UI components
│   ├── __init__.py
│   ├── search_table.py            # Requirements search table
│   ├── genie_chat.py              # Databricks Genie interface
│   ├── convergence_dashboard.py   # Convergence visualizations
│   ├── education_panel.py         # Program education content
│   ├── issue_reporter.py          # Issue reporting form
│   └── ai_observability.py        # AI interaction tracking
├── utils/                          # Utility functions
│   ├── __init__.py
│   └── data_loader.py             # Data loading functions
└── data/                           # Sample data
    ├── sample_requirements.csv
    ├── sample_programs.csv
    └── sample_applications.csv
```

### Data Model

#### Requirements Table Schema
```
requirement_id: Unique identifier for the requirement
program: Compliance program (FRC, SOC2, PCI)
control_id: Control identifier
control_name: Name of the control
requirement_description: Detailed requirement description
evidence_type: Type of evidence needed
frequency: How often evidence is required
application: Related application/system
capability: Business capability
```

#### Programs Table Schema
```
program_id: Unique identifier
program_name: Full name of the program
program_code: Short code (FRC, SOC2, PCI)
description: Program description
importance: Why the program matters
regulatory_body: Governing organization
```

#### Applications Table Schema
```
application_id: Unique identifier
application_name: Name of the application
capability: Business capability
owner: Application owner
programs: Comma-separated list of applicable programs
control_count: Number of controls
```

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- Databricks workspace with SQL Warehouse
- Databricks Genie Space configured
- Access token with appropriate permissions

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd thardaway
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your Databricks credentials
   ```

5. **Update .env file**
   ```
   DATABRICKS_SERVER_HOSTNAME=your-workspace.cloud.databricks.com
   DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/your-warehouse-id
   DATABRICKS_TOKEN=your-token-here
   GENIE_SPACE_ID=your-genie-space-id
   DATABASE_NAME=rirm
   ```

### Running the Application

#### Local Development
```bash
python app.py
```
Access the application at: `http://localhost:8050`

#### Production Deployment
```bash
gunicorn app:server -b 0.0.0.0:8050 --workers 4
```

### Databricks Deployment

#### Option 1: Databricks Apps (Recommended)
1. Create a new Databricks App in your workspace
2. Upload the entire project directory
3. Set environment variables in the App configuration
4. Deploy the app

#### Option 2: Notebook-based Deployment
1. Create a new notebook in Databricks
2. Install requirements: `%pip install -r requirements.txt`
3. Import and run the app: `import app; app.app.run_server()`

## Databricks Genie Integration

### Setting Up Genie Space

1. **Create a Genie Space** in your Databricks workspace
2. **Add Data Sources**: Include your requirements, programs, and applications tables
3. **Configure Context**: Add domain-specific context about compliance programs
4. **Test Queries**: Verify Genie can answer compliance-related questions

### Example Genie Queries

```sql
-- The app translates natural language to SQL using Genie
-- Example queries users might ask:

"What are the overlapping controls between FRC and SOC2?"
"Show me all PCI requirements for the Payment Gateway application"
"What evidence is needed for access control requirements?"
"Which applications have the most compliance requirements?"
"Explain the difference between SOC2 and PCI requirements"
```

### Genie Configuration in Code

The app uses the Databricks SQL Connector to query Genie:

```python
genie_query = f"""
SELECT ai_query('{GENIE_SPACE_ID}', '{question}') as response
"""
```

## Data Management

### Loading Data from Delta Tables

To use production Delta tables instead of sample CSV files, update `utils/data_loader.py`:

```python
def load_requirements_data(use_sample=False):
    from pyspark.sql import SparkSession
    spark = SparkSession.builder.getOrCreate()
    df = spark.read.format("delta").table(REQUIREMENTS_TABLE).toPandas()
    return df
```

### Updating Sample Data

Sample data is located in the `data/` directory:
- `sample_requirements.csv`: Compliance requirements
- `sample_programs.csv`: Program information
- `sample_applications.csv`: Application metadata

To add new requirements:
1. Edit the CSV file
2. Follow the existing schema
3. Restart the application

### Data Schema Migration

If you need to modify the schema:
1. Update the schema in `utils/data_loader.py`
2. Update component files that reference the data
3. Migrate existing data to new schema
4. Test all features with new schema

## Functional Requirements Mapping

| Requirement | Feature | Component |
|------------|---------|-----------|
| RIRM-21 | Search requirements by program and control | `search_table.py` |
| RIRM-22 | View requirement convergence dashboard | `convergence_dashboard.py` |
| RIRM-23 | GRC compliance landscape education | `education_panel.py`, `genie_chat.py` |
| RIRM-24 | Data issue reporting | `issue_reporter.py` |
| RIRM-25 | Compliance scope by application | `search_table.py` (filtering) |
| RIRM-26 | View evidence requirement details | `search_table.py` (detail panel) |
| RIRM-27 | Program education ("Why is it important?") | `education_panel.py` |
| RIRM-28 | AI output observability | `ai_observability.py` |

## Customization

### Adding New Compliance Programs

1. **Update config.py**:
   ```python
   PROGRAM_INFO = {
       'HIPAA': {
           'name': 'Health Insurance Portability and Accountability Act',
           'summary': '...',
           'importance': '...',
           'key_controls': [...],
           'color': '#hexcolor'
       }
   }
   ```

2. **Add data** to `sample_requirements.csv` with program='HIPAA'

3. **Restart application**

### Customizing UI Theme

The application uses Bootstrap themes. To change:

1. **Update theme** in `app.py`:
   ```python
   external_stylesheets=[dbc.themes.DARKLY]  # or FLATLY, PULSE, etc.
   ```

2. **Customize colors** in `config.py`:
   ```python
   COLOR_SCHEME = {
       'primary': '#your-color',
       ...
   }
   ```

### Adding Custom Visualizations

1. Create new component in `components/`
2. Import in `app.py`
3. Add to appropriate tab in layout
4. Create callbacks for interactivity

## Troubleshooting

### Common Issues

**Issue**: "No module named 'databricks'"
- **Solution**: `pip install databricks-sql-connector`

**Issue**: "Cannot connect to Databricks"
- **Solution**: Verify `DATABRICKS_TOKEN` and `DATABRICKS_SERVER_HOSTNAME` in `.env`

**Issue**: "Genie query failed"
- **Solution**: Verify `GENIE_SPACE_ID` is correct and accessible

**Issue**: "No data displayed"
- **Solution**: Check that CSV files exist in `data/` directory

### Debug Mode

Enable debug logging:
```python
# In app.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Security Considerations

### Authentication
- Implement Databricks OAuth for user authentication
- Use RBAC to control access to sensitive features
- The AI Observability tab should be admin-only

### Data Protection
- Store credentials in environment variables
- Never commit `.env` file to version control
- Use HTTPS in production
- Encrypt sensitive data in Delta tables

### Compliance
- Log all data access for audit trails
- Implement data retention policies
- Regular security assessments
- Follow least privilege principle

## Performance Optimization

### Caching
Implement caching for frequently accessed data:
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def load_requirements_data():
    # ... loading logic
```

### Lazy Loading
Load data only when needed:
- Use callbacks with `prevent_initial_call=True`
- Implement pagination for large tables
- Load visualizations on-demand

### Database Optimization
- Use Delta table partitioning
- Create indexes on frequently queried columns
- Use Databricks caching for hot data

## Monitoring and Maintenance

### Application Monitoring
- Monitor application logs
- Track user interactions via AI observability
- Set up alerts for errors

### Data Quality
- Regular audits of requirements data
- Review and address reported issues
- Update educational content as programs evolve

### Updates
- Keep dependencies up to date
- Monitor Databricks API changes
- Test thoroughly before production updates

## API Reference

### Main Components

#### SearchTable
```python
create_search_table(df: pd.DataFrame) -> html.Div
```
Creates searchable requirements table with filtering and detail view.

#### GenieInterface
```python
create_genie_interface() -> html.Div
```
Creates Databricks Genie chat interface.

#### ConvergenceDashboard
```python
create_convergence_dashboard(df: pd.DataFrame) -> html.Div
```
Creates program overlap and convergence visualizations.

#### EducationPanel
```python
create_education_panel(programs_df: pd.DataFrame) -> dbc.Card
```
Creates educational content panel for compliance programs.

#### IssueReporter
```python
create_issue_reporter() -> html.Div
```
Creates data issue reporting form.

#### AIObservability
```python
create_observability_dashboard() -> html.Div
log_ai_interaction(question, response, timestamp, user, error) -> None
```
Creates AI monitoring dashboard and logs interactions.

### Data Loaders

```python
load_requirements_data(use_sample=True) -> pd.DataFrame
load_program_data(use_sample=True) -> pd.DataFrame
load_application_data(use_sample=True) -> pd.DataFrame
get_requirements_by_program(program_code) -> pd.DataFrame
get_requirements_by_application(application_name) -> pd.DataFrame
get_shared_requirements(program1, program2) -> pd.DataFrame
```

## Contributing

### Code Standards
- Follow PEP 8 style guide
- Add docstrings to all functions
- Include type hints where appropriate
- Write unit tests for new features

### Testing
```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=./ tests/
```

## License

[Your License Here]

## Support

For issues and questions:
- Create an issue in the repository
- Contact the compliance team
- Refer to Databricks documentation for platform-specific questions

## Changelog

### Version 1.0.0 (Initial Release)
- Complete implementation of all 8 functional requirements
- Databricks Genie integration
- Sample data and documentation
- Production-ready architecture

---

**Last Updated**: 2025-01-18
**Version**: 1.0.0
**Maintainer**: Compliance Engineering Team
