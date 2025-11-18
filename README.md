# Requirements Information Risk Management (RIRM) Dashboard

A comprehensive Databricks Dash application for managing compliance requirements across FRC, SOC2, and PCI programs with AI-powered assistance via Databricks Genie.

## Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd thardaway

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Databricks credentials

# Run the application
python app.py
```

Visit: `http://localhost:8050`

## Features

### 🔍 Requirements Search
- Full-text search across all compliance requirements
- Filter by program (FRC, SOC2, PCI)
- Filter by application and capability
- View detailed requirement information
- Export to Excel

### 📊 Convergence Dashboard
- Visual overlap matrix showing shared controls between programs
- Program comparison tool
- Convergence metrics and statistics
- Identify opportunities for efficiency

### 🤖 AI Assistant (Databricks Genie)
- Natural language queries about compliance
- Ask questions like "What controls overlap between FRC and SOC2?"
- Context-aware responses
- Educational content delivery

### 📚 Compliance Education
- Detailed information on each compliance program
- "Why it matters" explanations
- Key control areas
- Quick facts and comparisons

### 🚩 Issue Reporting
- Report data inaccuracies
- Track data quality concerns
- Categorize and prioritize issues
- Built-in FAQs

### 📈 AI Observability (Admin)
- Monitor AI interaction quality
- Track usage patterns
- Export logs for fine-tuning
- Error monitoring and analysis

## Architecture

**Built with:**
- **Dash/Plotly**: Interactive web framework
- **Databricks SQL**: Data warehouse connection
- **Databricks Genie**: AI-powered Q&A
- **Pandas**: Data manipulation
- **Bootstrap**: UI components

**Project Structure:**
```
├── app.py                      # Main application
├── config.py                   # Configuration
├── components/                 # UI components
│   ├── search_table.py
│   ├── genie_chat.py
│   ├── convergence_dashboard.py
│   ├── education_panel.py
│   ├── issue_reporter.py
│   └── ai_observability.py
├── utils/                      # Utility functions
│   └── data_loader.py
└── data/                       # Sample data
    ├── sample_requirements.csv
    ├── sample_programs.csv
    └── sample_applications.csv
```

## Functional Requirements Coverage

| ID | Requirement | Status |
|----|-------------|--------|
| RIRM-21 | Search requirements by program and control | ✅ Complete |
| RIRM-22 | View testing requirement convergence | ✅ Complete |
| RIRM-23 | GRC compliance landscape education | ✅ Complete |
| RIRM-24 | Data issue reporting | ✅ Complete |
| RIRM-25 | Compliance scope by application | ✅ Complete |
| RIRM-26 | View evidence requirement details | ✅ Complete |
| RIRM-27 | Program education | ✅ Complete |
| RIRM-28 | AI output observability | ✅ Complete |

## Configuration

### Environment Variables

Create a `.env` file with the following:

```env
# Databricks Configuration
DATABRICKS_SERVER_HOSTNAME=your-workspace.cloud.databricks.com
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/your-warehouse-id
DATABRICKS_TOKEN=your-databricks-token

# Genie Configuration
GENIE_SPACE_ID=your-genie-space-id

# Database
DATABASE_NAME=rirm
```

### Databricks Setup

1. **Create SQL Warehouse**: Set up a SQL warehouse in your Databricks workspace
2. **Create Genie Space**: Configure a Genie space with your compliance data
3. **Generate Token**: Create a personal access token with appropriate permissions
4. **Create Tables**: Load your requirements data into Delta tables (or use sample CSV files)

## Data Model

### Requirements Table
- `requirement_id`: Unique identifier
- `program`: FRC, SOC2, or PCI
- `control_id`: Control identifier
- `control_name`: Control name
- `requirement_description`: Detailed description
- `evidence_type`: Type of evidence required
- `frequency`: Testing frequency
- `application`: Related application
- `capability`: Business capability

### Programs Table
- `program_id`: Unique identifier
- `program_name`: Full program name
- `program_code`: Short code
- `description`: Program description
- `importance`: Why it matters
- `regulatory_body`: Governing organization

### Applications Table
- `application_id`: Unique identifier
- `application_name`: Application name
- `capability`: Business capability
- `owner`: Application owner
- `programs`: Applicable programs
- `control_count`: Number of controls

## Deployment

### Local Development
```bash
python app.py
```

### Production with Gunicorn
```bash
gunicorn app:server -b 0.0.0.0:8050 --workers 4
```

### Databricks Apps
1. Create new Databricks App in your workspace
2. Upload project files
3. Configure environment variables
4. Deploy

See [DOCUMENTATION.md](DOCUMENTATION.md) for detailed deployment instructions.

## Usage Examples

### Searching Requirements
1. Navigate to "Requirements Search" tab
2. Use search box to find requirements containing specific terms
3. Use dropdowns to filter by program or application
4. Click on a requirement to view full details

### Comparing Programs
1. Go to "Requirement Convergence" tab
2. View the overlap matrix to see shared controls
3. Use the comparison tool to analyze two specific programs
4. Review convergence statistics

### Asking Questions with Genie
1. Navigate to "AI Assistant" tab
2. Type a question like "What are the encryption requirements for PCI?"
3. Click "Ask Genie" to get AI-powered response
4. Use suggested questions for common queries

### Reporting Issues
1. Go to "Report Issues" tab
2. Select issue type and priority
3. Describe the issue in detail
4. Provide your contact information
5. Submit for review

## Customization

### Adding New Programs
Edit `config.py` to add new compliance programs:

```python
PROGRAM_INFO = {
    'NEWPROG': {
        'name': 'New Program Name',
        'summary': 'Description',
        'importance': 'Why it matters',
        'key_controls': ['Control 1', 'Control 2'],
        'color': '#hexcolor'
    }
}
```

### Modifying UI Theme
Change Bootstrap theme in `app.py`:

```python
external_stylesheets=[dbc.themes.DARKLY]  # or FLATLY, PULSE, etc.
```

## Troubleshooting

**Q: Application won't start**
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify Python version is 3.8 or higher

**Q: Can't connect to Databricks**
- Verify `.env` file has correct credentials
- Test connection with `databricks-sql-connector` separately
- Check network/firewall settings

**Q: Genie queries failing**
- Verify `GENIE_SPACE_ID` is correct
- Ensure Genie space is properly configured
- Check token has appropriate permissions

**Q: No data showing**
- Verify CSV files exist in `data/` directory
- Check file permissions
- Review console for error messages

## Security

- **Never commit** `.env` file or credentials
- Use **HTTPS** in production
- Implement **authentication** for production deployments
- Restrict **AI Observability** tab to admin users only
- Follow **least privilege** principle for database access

## Performance

- Uses **caching** for frequently accessed data
- Implements **pagination** for large tables
- **Lazy loading** for heavy visualizations
- Compatible with **Delta table partitioning**

## Contributing

Contributions are welcome! Please:
1. Follow PEP 8 style guidelines
2. Add docstrings to functions
3. Include tests for new features
4. Update documentation

## Documentation

- [Full Documentation](DOCUMENTATION.md) - Comprehensive guide
- [Databricks Dash](https://www.databricks.com/product/dashboards) - Platform docs
- [Databricks Genie](https://docs.databricks.com/genie/index.html) - AI assistant docs

## Support

For questions or issues:
- Check [DOCUMENTATION.md](DOCUMENTATION.md)
- Review Databricks documentation
- Contact compliance team

## License

[Your License Here]

## Acknowledgments

Built for Requirements Information Risk Management with support for:
- Federal Risk and Compliance (FRC)
- Service Organization Control 2 (SOC2)
- Payment Card Industry DSS (PCI)

---

**Version**: 1.0.0
**Last Updated**: 2025-01-18
**Maintained by**: Compliance Engineering Team
