# Databricks notebook source
# MAGIC %md
# MAGIC # Genie Integration Test Setup
# MAGIC Creates all required resources for testing genie import/export:
# MAGIC - UC table (idempotent)
# MAGIC - Tmp volume (idempotent)
# MAGIC - SQL warehouse
# MAGIC - Test genie space
# MAGIC
# MAGIC **Note**: Genie spaces cannot be deleted via API and must be removed manually.

# COMMAND ----------

# MAGIC %pip install databricks-sdk==0.74.0
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

import logging
import sys

logging.basicConfig(stream=sys.stdout, level=logging.INFO)
logger = logging.getLogger(__name__)

# COMMAND ----------

from databricks.sdk import WorkspaceClient

from integration_test_utils.setup_and_teardown.config import CATALOG, SCHEMA
from integration_test_utils.setup_and_teardown.genie.setup import (
    setup_sql_warehouse,
    setup_tmp_volume,
    setup_uc_table,
)

# COMMAND ----------

# Initialize clients
w = WorkspaceClient()
host = w.config.host
username = w.current_user.me().user_name
user_workspace_path = f"/Workspace/Users/{username}"

logger.info(f"Host: {host}")
logger.info(f"User workspace: {user_workspace_path}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Setup UC Table and Volume

# COMMAND ----------

table_name = f"{CATALOG}.{SCHEMA}.animal_fun_facts"
tmp_volume_name = f"{CATALOG}.{SCHEMA}.tmp"

setup_uc_table(table_name)
logger.info(f"✓ UC table ready: {table_name}")

setup_tmp_volume(tmp_volume_name)
logger.info(f"✓ Tmp volume ready: {tmp_volume_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Get/Create SQL Warehouse

# COMMAND ----------

warehouse_id = setup_sql_warehouse(host, dbutils)
logger.info(f"✓ SQL warehouse ready: {warehouse_id}")
