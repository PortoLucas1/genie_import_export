# Databricks notebook source
# MAGIC %md
# MAGIC # Genie Integration Test Teardown
# MAGIC Deletes UC resources and exported files created during testing.
# MAGIC
# MAGIC **Note**: Genie spaces cannot be deleted via API and must be removed manually.

# COMMAND ----------

import logging
import sys

logging.basicConfig(stream=sys.stdout, level=logging.INFO)
logger = logging.getLogger(__name__)

# COMMAND ----------

from integration_test_utils.setup_and_teardown.config import CATALOG, SCHEMA
from integration_test_utils.setup_and_teardown.genie.teardown import (
    delete_file_if_exists,
    delete_uc_table,
    delete_volume,
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Delete UC Table

# COMMAND ----------

table_name = f"{CATALOG}.{SCHEMA}.animal_fun_facts"
delete_uc_table(table_name)
logger.info(f"✓ Deleted table: {table_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Delete Tmp Volume

# COMMAND ----------

tmp_volume_name = f"{CATALOG}.{SCHEMA}.tmp"
delete_volume(tmp_volume_name)
logger.info(f"✓ Deleted volume: {tmp_volume_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Delete Exported JSON Files

# COMMAND ----------

try:
    dbutil_context = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
    workspace_bundle_path = dbutil_context.rootPath().get()
    json_export_path = f"{workspace_bundle_path}/files/genie_export.json"

    if delete_file_if_exists(json_export_path):
        logger.info(f"✓ Deleted JSON export: {json_export_path}")
    else:
        logger.info(f"ℹ JSON export not found: {json_export_path}")
except Exception as e:
    logger.warning(f"⚠ Could not delete JSON export: {e}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Teardown Complete

# COMMAND ----------

logger.info("\n" + "=" * 80)
logger.info("✓ TEARDOWN COMPLETE")
logger.info("=" * 80)
logger.info("Deleted resources:")
logger.info(f"  - UC table: {table_name}")
logger.info(f"  - Tmp volume: {tmp_volume_name}")
logger.info("  - Exported JSON files (if found)")
logger.info("=" * 80)
logger.info("\n⚠ IMPORTANT: MANUAL DELETION REQUIRED")
logger.info("=" * 80)
logger.info("Genie spaces CANNOT be deleted via API")
logger.info("")
logger.info("Please manually delete genie spaces from the UI:")
logger.info("1. Navigate to your workspace")
logger.info("2. Find genie spaces in your user directory")
logger.info("3. Delete them manually from the UI")
logger.info("")
logger.info("Genie spaces will be orphaned after table deletion")
logger.info("=" * 80)
