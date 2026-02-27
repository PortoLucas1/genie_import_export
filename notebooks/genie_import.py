# Databricks notebook source
# MAGIC %md
# MAGIC # Genie Import
# MAGIC Creates or updates a Genie Space based on the JSON export.

# COMMAND ----------

# Add the utilities path to the PYTHONPATH
import sys

path = "../../../.."
if path not in sys.path:
    sys.path.insert(0, "../../../..")

# Developer only - delete this line
import components._dev.setup_local_path  # noqa: F401

# COMMAND ----------

dbutil_context = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
host = dbutil_context.apiUrl().get()
username = dbutil_context.userName().get()
user_workspace_path = f"/Users/{username}"

dbutils.widgets.text("host", host, "host name")
dbutils.widgets.text("warehouse_id", "", "sql warehouse id")
dbutils.widgets.text("json_path", "./genie_export.json", "genie json path")
dbutils.widgets.text("target_genie_dir", user_workspace_path, "tgt genie directory")
dbutils.widgets.text("target_genie_space_id", "", "target genie space id")

host = dbutils.widgets.get("host")
warehouse_id = dbutils.widgets.get("warehouse_id")
json_path = dbutils.widgets.get("json_path")

target_genie_dir = dbutils.widgets.get("target_genie_dir")
target_genie_space_id = dbutils.widgets.get("target_genie_space_id")


# COMMAND ----------


from genie_import_export import ImportGenie

import_genie = ImportGenie(
    host=host,
    dbutils=dbutils,
    json_path=json_path,
    target_genie_dir=target_genie_dir,
    target_genie_space_id=target_genie_space_id,
    warehouse_id=warehouse_id,
)

import_genie.import_or_update()
