"""
Configuration file for RIRM Dashboard
Store environment-specific settings and constants
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Application settings
APP_TITLE = "Requirements Information Risk Management (RIRM)"
APP_DESCRIPTION = "Comprehensive compliance and risk management dashboard for FRC, SOC2, and PCI programs"

# Databricks connection settings
DATABRICKS_SERVER_HOSTNAME = os.getenv('DATABRICKS_SERVER_HOSTNAME', 'your-workspace.cloud.databricks.com')
DATABRICKS_HTTP_PATH = os.getenv('DATABRICKS_HTTP_PATH', '/sql/1.0/warehouses/your-warehouse-id')
DATABRICKS_TOKEN = os.getenv('DATABRICKS_TOKEN', '')

# Databricks Genie settings
GENIE_SPACE_ID = os.getenv('GENIE_SPACE_ID', 'your-genie-space-id')

# Database/Schema settings
DATABASE_NAME = os.getenv('DATABASE_NAME', 'rirm')
REQUIREMENTS_TABLE = f"{DATABASE_NAME}.requirements"
PROGRAMS_TABLE = f"{DATABASE_NAME}.programs"
APPLICATIONS_TABLE = f"{DATABASE_NAME}.applications"
ISSUES_TABLE = f"{DATABASE_NAME}.issues"
AI_LOG_TABLE = f"{DATABASE_NAME}.ai_interaction_log"

# Compliance Programs
COMPLIANCE_PROGRAMS = ['FRC', 'SOC2', 'PCI']

# Program descriptions for education (RIRM-23, RIRM-27)
PROGRAM_INFO = {
    'FRC': {
        'name': 'Federal Risk and Compliance',
        'summary': 'FRC ensures federal compliance with government regulations and security standards.',
        'importance': 'Critical for organizations working with federal agencies and handling sensitive government data.',
        'key_controls': ['Access Control', 'Audit Logging', 'Data Encryption', 'Incident Response'],
        'color': '#1f77b4'
    },
    'SOC2': {
        'name': 'Service Organization Control 2',
        'summary': 'SOC2 is a framework for managing customer data based on five trust service principles.',
        'importance': 'Essential for building trust with customers and demonstrating security practices.',
        'key_controls': ['Security', 'Availability', 'Processing Integrity', 'Confidentiality', 'Privacy'],
        'color': '#ff7f0e'
    },
    'PCI': {
        'name': 'Payment Card Industry Data Security Standard',
        'summary': 'PCI DSS protects cardholder data and ensures secure payment processing.',
        'importance': 'Required for any organization that accepts, processes, stores, or transmits credit card information.',
        'key_controls': ['Network Security', 'Data Protection', 'Vulnerability Management', 'Access Control'],
        'color': '#2ca02c'
    }
}

# Issue types for reporting (RIRM-24)
ISSUE_TYPES = [
    {'label': 'Data Accuracy', 'value': 'accuracy'},
    {'label': 'Missing Information', 'value': 'missing'},
    {'label': 'Incorrect Mapping', 'value': 'mapping'},
    {'label': 'Outdated Information', 'value': 'outdated'},
    {'label': 'Other', 'value': 'other'}
]

# Table columns configuration
REQUIREMENTS_COLUMNS = [
    'requirement_id',
    'program',
    'control_id',
    'control_name',
    'requirement_description',
    'evidence_type',
    'frequency',
    'application',
    'capability'
]

# Chart color scheme
COLOR_SCHEME = {
    'primary': '#1f77b4',
    'secondary': '#ff7f0e',
    'success': '#2ca02c',
    'danger': '#d62728',
    'warning': '#ff9800',
    'info': '#17a2b8'
}
