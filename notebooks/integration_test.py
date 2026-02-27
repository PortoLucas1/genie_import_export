# Databricks notebook source
# MAGIC %md
# MAGIC # Genie Import/Export Integration Test
# MAGIC
# MAGIC Tests the complete genie export and import cycle:
# MAGIC 1. Setup UC resources (table, volume, warehouse)
# MAGIC 2. Create initial test Genie space from bundled JSON
# MAGIC 3. Export the Genie space to JSON
# MAGIC 4. Import as new Genie space (test create)
# MAGIC 5. Update the Genie space (test update)

# COMMAND ----------

# MAGIC %pip install databricks-sdk==0.74.0
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

import json
import logging
import sys

logging.basicConfig(stream=sys.stdout, level=logging.INFO)
logger = logging.getLogger(__name__)

# COMMAND ----------

# Add the utilities path to PYTHONPATH
sys.path.insert(0, "../../../..")

# Developer only - delete this line
# COMMAND ----------
from databricks.sdk import WorkspaceClient

import components._dev.setup_local_path  # noqa: F401
from components.genie.genie_import_export.genie_import_export import ExportGenie, ImportGenie
from integration_test_utils.setup_and_teardown.config import CATALOG, SCHEMA
from integration_test_utils.setup_and_teardown.genie.setup import (
    setup_tmp_volume,
    setup_uc_table,
)

# COMMAND ----------

# Initialize workspace client
w = WorkspaceClient()
host = w.config.host
username = w.current_user.me().user_name
user_workspace_path = f"/Workspace/Users/{username}"

logger.info(f"Host: {host}")
logger.info(f"User workspace: {user_workspace_path}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Setup Resources

# COMMAND ----------

table_name = f"{CATALOG}.{SCHEMA}.animal_fun_facts"
tmp_volume_name = f"{CATALOG}.{SCHEMA}.tmp"
export_volume_path = f"/Volumes/{CATALOG}/{SCHEMA}/tmp"

setup_uc_table(table_name)
logger.info(f"✓ UC table ready: {table_name}")

setup_tmp_volume(tmp_volume_name)
logger.info(f"✓ Tmp volume ready: {tmp_volume_name}")

# For integration tests, use an existing warehouse instead of creating one
# This avoids permission issues and speeds up the test
try:
    w_temp = WorkspaceClient()
    warehouses = list(w_temp.warehouses.list())
    if warehouses:
        warehouse_id = warehouses[0].id
        logger.info(f"✓ Using existing SQL warehouse: {warehouse_id}")
    else:
        raise RuntimeError("No SQL warehouses available in workspace")
except Exception as e:
    logger.error(f"Error finding SQL warehouse: {e}")
    raise RuntimeError(f"Failed to retrieve SQL warehouse: {e}") from e

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Create Initial Test Genie Space

# COMMAND ----------

bundled_json_path = "../../../../integration_test_utils/setup_and_teardown/genie/genie_export.json"

with open(bundled_json_path) as f:
    test_json = json.load(f)

import_genie = ImportGenie(
    host=host,
    dbutils=dbutils,
    json_path=bundled_json_path,
    target_genie_dir=user_workspace_path,
    warehouse_id=warehouse_id,
)

create_response = import_genie.create_genie(test_json)
initial_genie_space_id = create_response.json()["space_id"]

logger.info(f"✓ Created initial test Genie space: {initial_genie_space_id}")
logger.info(f"Genie URL: {host}/genie/rooms/{initial_genie_space_id}")

assert create_response.status_code == 200, "Failed to create initial test Genie"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Test Export

# COMMAND ----------

export_genie = ExportGenie(
    host=host,
    dbutils=dbutils,
    root_dir=export_volume_path,
    source_genie_space_id=initial_genie_space_id,
    genie_export_filename="genie_export_test",
)

export_status = export_genie.export()
export_file_path = f"{export_volume_path}/genie_export_test.json"

logger.info(f"✓ Exported Genie to: {export_file_path}")

assert export_status == 200, f"Export failed with status {export_status}"

# Verify file exists
try:
    dbutils.fs.head(export_file_path, 1)
    logger.info(f"✓ Export file exists: {export_file_path}")
except Exception as e:
    raise AssertionError(f"Export file not found: {export_file_path}") from e

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Test Import (Create New Genie)

# COMMAND ----------

import_genie_new = ImportGenie(
    host=host,
    dbutils=dbutils,
    json_path=export_file_path,
    target_genie_dir=user_workspace_path,
    warehouse_id=warehouse_id,
)

create_status = import_genie_new.import_or_update()
logger.info("✓ Created new Genie space from exported JSON")

assert create_status == 200, f"Import (create) failed with status {create_status}"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Test Import (Update Existing Genie)

# COMMAND ----------

# Read the exported JSON and modify it
import time

with open(export_file_path) as f:
    update_json = json.load(f)

timestamp = int(time.time())
update_json["title"] = f"Updated Test Genie {timestamp}"
update_json["description"] = f"Updated description for integration test (run {timestamp})"

# Write updated JSON to tmp file
updated_json_path = f"{export_volume_path}/genie_export_updated.json"
with open(updated_json_path, "w") as f:
    json.dump(update_json, f)

logger.info(f"Created updated JSON at: {updated_json_path}")

# COMMAND ----------

# Update the initial Genie space with modified JSON
import_genie_update = ImportGenie(
    host=host,
    dbutils=dbutils,
    json_path=updated_json_path,
    target_genie_space_id=initial_genie_space_id,
)

update_response = import_genie_update.update_genie(update_json)
logger.info(f"✓ Updated Genie space: {initial_genie_space_id}")
logger.info(f"Updated Genie URL: {host}/genie/rooms/{initial_genie_space_id}")

assert update_response.status_code == 200, (
    f"Import (update) failed with status {update_response.status_code}"
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Integration Test Results

# COMMAND ----------

logger.info("\n" + "=" * 80)
logger.info("✓ ALL INTEGRATION TESTS PASSED")
logger.info("=" * 80)
logger.info("Tests completed successfully:")
logger.info(f"  1. ✓ Created UC table: {table_name}")
logger.info(f"  2. ✓ Created tmp volume: {tmp_volume_name}")
logger.info(f"  3. ✓ Retrieved/created SQL warehouse: {warehouse_id}")
logger.info(f"  4. ✓ Created initial Genie space: {initial_genie_space_id}")
logger.info(f"  5. ✓ Exported Genie to: {export_file_path}")
logger.info("  6. ✓ Created new Genie from export")
logger.info("  7. ✓ Updated existing Genie space")
logger.info("=" * 80)
logger.info("\n⚠ MANUAL CLEANUP REQUIRED")
logger.info("Genie spaces cannot be deleted via API")
logger.info("Please manually delete the created Genie spaces from the UI")
logger.info("=" * 80)
