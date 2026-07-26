# create_az_sql_db.tf (Keep only the SQL resources)

resource "random_password" "sql_password" {
  length           = 16
  special          = true
  # Remove symbols that break Bash ($) or ODBC (;)
  override_special = "!#%&*()-_=+[]{}<>:?" 
}

resource "azurerm_key_vault" "vault" {
  name                        = "kg-elec-prices-995716" #first 6 numbers of subscription_id
  location                    = azurerm_resource_group.my_rg.location
  resource_group_name         = azurerm_resource_group.my_rg.name
  tenant_id                   = data.azurerm_client_config.current.tenant_id
  sku_name                    = "standard"

  # This allows GitHub Actions to manage the secrets
  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = data.azurerm_client_config.current.object_id
    secret_permissions = ["Get", "List", "Set", "Delete", "Purge", "Recover"]
  }

  # This allows you to see the secrets in azure portal
  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = var.admin_object_id 
    secret_permissions = ["Get", "List", "Set"]
  }
}

resource "azurerm_key_vault_secret" "sql_pass_secret" {
  name         = "sql-admin-password"
  value        = random_password.sql_password.result
  key_vault_id = azurerm_key_vault.vault.id
}

resource "azurerm_mssql_server" "sql_server" {
  name                         = "sql-server-electricity-prices-jsc2"
  resource_group_name          = azurerm_resource_group.my_rg.name
  location                     = azurerm_resource_group.my_rg.location
  version                      = "12.0"
  administrator_login          = "sqladmin"
  administrator_login_password = random_password.sql_password.result
}

resource "azurerm_mssql_database" "sql_db" {
  name         = "db-electricity-prices"
  server_id    = azurerm_mssql_server.sql_server.id
  sku_name     = "Basic"
}

resource "azurerm_mssql_firewall_rule" "allow_azure_services" {
  name             = "AllowAllAzureIPs"
  server_id        = azurerm_mssql_server.sql_server.id
  start_ip_address = "0.0.0.0"
  end_ip_address   = "0.0.0.0"
}


# This resource will ONLY run when a NEW database is created
resource "null_resource" "db_initial_setup" {
  triggers = {
    database_id = azurerm_mssql_database.sql_db.id
  }

  depends_on = [
    azurerm_mssql_database.sql_db, 
    azurerm_mssql_firewall_rule.allow_azure_services
  ]

  provisioner "local-exec" {
    environment = {
      DB_SERVER   = azurerm_mssql_server.sql_server.fully_qualified_domain_name
      DB_NAME     = azurerm_mssql_database.sql_db.name
      DB_USER     = azurerm_mssql_server.sql_server.administrator_login
      DB_PASSWORD = random_password.sql_password.result

      # sqlcmd looks for this variable 
      SQLCMDPASSWORD = random_password.sql_password.result 

      # Reference that the 'portfolio' folder is the base for all custom imports
      PYTHONPATH  = abspath("${path.module}/../../")
    }

    command = <<EOT

      set -e # Stops the pipeline if Python crashes

      # Give Azure SQL 15 seconds to wake up its login system
      echo "Waiting for SQL Server to initialize authentication..."
      sleep 15

      # Full path to sqlcmd on Ubuntu runners
      SQLCMD="/opt/mssql-tools18/bin/sqlcmd"

      # sqlcmd will automatically use the SQLCMDPASSWORD env var
      # -C is added to trust the server certificate (required for Driver 18)

      # Define common connection string
      CONN="$SQLCMD -S $DB_SERVER -d $DB_NAME -U $DB_USER -C"
      T_PATH="${path.module}/../SQL_templates"

      echo "Phase 1: Uploading Raw Data via Python..."
      pip install -r ${path.module}/../requirements.txt
      python ${path.module}/../kaggle_data/upload_data_to_az_sql_db.py

      # echo "Phase 2: Creating Performance Indexes..."
      # sqlcmd $CONN -i $T_PATH/create_index.sql

      echo "Phase 3: Creating layer view vw_inflation_adjusted_prices..."
      sqlcmd $CONN -i $T_PATH/vw_inflation_adjusted_prices.sql

      echo "Phase 4: Creating layer view vw_inflation_adjusted_prices_valid_states_and_sectors..."
      sqlcmd $CONN -i $T_PATH/vw_inflation_adjusted_prices_valid_states_and_sectors.sql

      echo "Phase 5: Creating Gold Layer view vw_InflationAdjustedPrices_gold...."
      sqlcmd $CONN -i $T_PATH/vw_InflationAdjustedPrices_gold.sql

      echo "Phase 6: Creating Snapshot table..."
      sqlcmd $CONN -i $T_PATH/create_snapshot_table.sql

      echo "Initialization complete. (Skipped: delete_view_table.sql and rename_view_table.sql)"
    EOT
  }
}