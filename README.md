# Genie Import/Export
A Databricks Asset Bundle (DAB) component for exporting and importing Genie Spaces across different environments through CI/CD automation. This component is a stopgap solution for the lack of DABs support.

## When to Use This Pattern
Export or import Genie Spaces in multiple environments using CI/CD.

**Key Benefits:**
- Avoid manual, error-prone and time-consuming updates to create/update Genie Spaces in every env
- Automated trigger-based deployments integrated with customer's CI/CD process

**Common use cases:**
- Deploy Genie Spaces via CI/CD (e.g., GitHub workflow, Jenkins)
- Move one Genie Space from the source environment (e.g., dev) to target environment (e.g., stage, prod)

## Quickstart
### 1. Create a Genie Space via UI
- Create a Genie Space and make all the necessary changes using the UI

### 2. Define resources via DABs
- Update `databricks.yml`

```yaml
variables:
   deployment_identity:       # Service principal for deployment
   host:                      # Databricks workspace hostname (e.g., https://my-workspace.cloud.databricks.com/)
   warehouse_id:              # SQL warehouse ID
   root_dir:                  # Working directory where the Genie JSON export will be created
   source_genie_space_id:     # Source Genie Space ID to export. Available from the Genie UI (or the URL)
   genie_export_filename:     # File name of the Genie JSON export
   target_genie_space_id:     # Target Genie Space ID to update. If None, a new Genie Space will be created
   target_genie_dir:          # Directory where the Genie Space will be created
   json_path:                 # Genie export JSON path
```

### 3. Export Genie
- Run the export job in the source environment
- Commit and push the JSON export to repo
- Create a PR to start the bundle deployment to dev
- Once merged to main, bundle deployment to prod will be triggered

### 4. Import Genie
- Run the import job in the target environment

## FAQ
### What are the requirements for importing/exporting a Genie Space?
- Source table must exist in Unity Catalog in both source and target environments
- Service Principal requires permission to the user's workspace, where the Genie Space gets created
- SQL warehouse ID must be specified for creating a new Genie Space
- For more details on Genie permission and requirements, see the [Genie API documentation](https://docs.databricks.com/api/workspace/genie)

### Can I run import and export jobs in the same environment?
You can run both the import and export jobs in any environment as long as `databricks.yml` is updated accordingly.

### Why do I need to push the JSON export to Git?
This allows version control, which the Genie UI currently doesn't support.

### Can I run import/export jobs via DAB rather than manually triggering the job?
Yes, include `databricks bundle run -t {env} job_genie_import`.

### Will there be a productized solution?
This component provides a production-ready solution and is available as a reusable component for Databricks deployments. Note that this is a stopgap solution while the Genie Product team is working on a more permanent solution.

### I need help. Where should I go?
For issues or questions:
- Check Databricks [Genie API documentation](https://docs.databricks.com/api/workspace/genie)
- Review DAB documentation: https://docs.databricks.com/dev-tools/bundles/
- Contact your Databricks team for help
