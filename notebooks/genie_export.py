# Databricks notebook source
# MAGIC %md
# MAGIC # Genie Export
# MAGIC Exports a Genie space in JSON
# MAGIC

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
dbutils.widgets.text("source_genie_space_id", "", "Space ID of the source genie space")
dbutils.widgets.text(
    "root_dir", user_workspace_path, "Base directory, where the JSON will be exported."
)
dbutils.widgets.text("genie_export_filename", "genie_export", "genie export filename")

host = dbutils.widgets.get("host")
root_dir = dbutils.widgets.get("root_dir")
source_genie_space_id = dbutils.widgets.get("source_genie_space_id")
genie_export_filename = dbutils.widgets.get("genie_export_filename")


# COMMAND ----------

from genie_import_export import ExportGenie

export_genie = ExportGenie(
    host,
    dbutils,
    root_dir,
    source_genie_space_id,
    genie_export_filename,
)

export_genie.export()
