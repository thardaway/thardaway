"""
Data loading utilities for RIRM Dashboard
Handles loading data from CSV, Delta tables, or Databricks SQL
"""

import pandas as pd
import os
from config import (
    REQUIREMENTS_TABLE,
    PROGRAMS_TABLE,
    APPLICATIONS_TABLE
)


def load_requirements_data(use_sample=True):
    """
    Load requirements data from Delta table or sample CSV

    Args:
        use_sample: If True, load from sample CSV. If False, load from Delta table

    Returns:
        pandas.DataFrame with requirements data
    """
    if use_sample:
        # Load from sample CSV file
        sample_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_requirements.csv')
        try:
            df = pd.read_csv(sample_file)
            return df
        except FileNotFoundError:
            # Return empty DataFrame with schema
            return create_empty_requirements_df()
    else:
        # In production, load from Delta table
        try:
            # from pyspark.sql import SparkSession
            # spark = SparkSession.builder.getOrCreate()
            # df = spark.read.format("delta").table(REQUIREMENTS_TABLE).toPandas()
            # return df
            pass
        except Exception as e:
            print(f"Error loading from Delta table: {str(e)}")
            return create_empty_requirements_df()


def load_program_data(use_sample=True):
    """
    Load compliance program data

    Args:
        use_sample: If True, load from sample CSV. If False, load from Delta table

    Returns:
        pandas.DataFrame with program data
    """
    if use_sample:
        sample_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_programs.csv')
        try:
            df = pd.read_csv(sample_file)
            return df
        except FileNotFoundError:
            return create_empty_programs_df()
    else:
        # In production, load from Delta table
        try:
            # from pyspark.sql import SparkSession
            # spark = SparkSession.builder.getOrCreate()
            # df = spark.read.format("delta").table(PROGRAMS_TABLE).toPandas()
            # return df
            pass
        except Exception as e:
            print(f"Error loading from Delta table: {str(e)}")
            return create_empty_programs_df()


def load_application_data(use_sample=True):
    """
    Load application/capability data

    Args:
        use_sample: If True, load from sample CSV. If False, load from Delta table

    Returns:
        pandas.DataFrame with application data
    """
    if use_sample:
        sample_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_applications.csv')
        try:
            df = pd.read_csv(sample_file)
            return df
        except FileNotFoundError:
            return create_empty_applications_df()
    else:
        # In production, load from Delta table
        pass


def create_empty_requirements_df():
    """Create empty requirements DataFrame with proper schema"""
    return pd.DataFrame(columns=[
        'requirement_id',
        'program',
        'control_id',
        'control_name',
        'requirement_description',
        'evidence_type',
        'frequency',
        'application',
        'capability'
    ])


def create_empty_programs_df():
    """Create empty programs DataFrame with proper schema"""
    return pd.DataFrame(columns=[
        'program_id',
        'program_name',
        'program_code',
        'description',
        'importance',
        'regulatory_body'
    ])


def create_empty_applications_df():
    """Create empty applications DataFrame with proper schema"""
    return pd.DataFrame(columns=[
        'application_id',
        'application_name',
        'capability',
        'owner',
        'programs',
        'control_count'
    ])


def get_requirements_by_program(program_code):
    """Get all requirements for a specific program"""
    df = load_requirements_data()
    return df[df['program'] == program_code]


def get_requirements_by_application(application_name):
    """Get all requirements for a specific application"""
    df = load_requirements_data()
    return df[df['application'] == application_name]


def get_shared_requirements(program1, program2):
    """Get requirements shared between two programs"""
    df = load_requirements_data()

    # Get control IDs for each program
    controls1 = set(df[df['program'] == program1]['control_id'])
    controls2 = set(df[df['program'] == program2]['control_id'])

    # Find shared control IDs
    shared_controls = controls1 & controls2

    # Return requirements for shared controls
    return df[df['control_id'].isin(shared_controls)]
