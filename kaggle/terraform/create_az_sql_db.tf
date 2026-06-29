# 1. Terraform & Provider Configuration
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0" #latest version
    }
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = true
    }
  }
}

# Get current Azure account info (needed for Key Vault permissions)
data "azurerm_client_config" "current" {}

# 2. Resource Group
resource "azurerm_resource_group" "my_rg" {
  name     = var.resource_group_name
  location = var.location
  tags = {
    environment = "Dev"
    source      = "terraform"
  }
}

# 3. Security: Generate a Random Password
resource "random_password" "sql_password" {
  length           = 16
  special          = true
  override_special = "!#$%&*()-_=+[]{}<>:?"
}

# 4. Security: Create Key Vault
resource "azurerm_key_vault" "vault" {
  name                        = "kaggle-elec-prices-${data.azurerm_client_config.current.subscription_id}" # must be a unique name
  location                    = azurerm_resource_group.my_rg.location
  resource_group_name         = azurerm_resource_group.my_rg.name
  enabled_for_disk_encryption = true
  tenant_id                   = data.azurerm_client_config.current.tenant_id
  sku_name                    = "standard"

  # Grant yourself access to see/manage secrets in the portal
  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = data.azurerm_client_config.current.object_id
    secret_permissions = ["Get", "List", "Set", "Delete", "Purge", "Recover"]
  }
}

# 5. Store the Random Password in Key Vault
resource "azurerm_key_vault_secret" "sql_pass_secret" {
  name         = "sql-admin-password"
  value        = random_password.sql_password.result
  key_vault_id = azurerm_key_vault.vault.id
}

# 6. Create the SQL Server
resource "azurerm_mssql_server" "sql_server" {
  name                         = "sql-server-electricity-prices-jsc"
  resource_group_name          = azurerm_resource_group.my_rg.name
  location                     = azurerm_resource_group.my_rg.location
  version                      = "12.0"
  administrator_login          = "sqladmin" # Use a generic admin name
  administrator_login_password = random_password.sql_password.result # Uses the random password

  tags = {
    environment = "Dev"
  }
}

# 7. Create the SQL Database
resource "azurerm_mssql_database" "sql_db" {
  name         = "db-electricity-prices"
  server_id    = azurerm_mssql_server.sql_server.id
  collation    = "SQL_Latin1_General_CP1_CI_AS"
  sku_name     = "Basic"
  tags = {
    environment = "Dev"
  }
}

# 8. Firewall Rule
resource "azurerm_mssql_firewall_rule" "allow_azure_services" {
  name             = "AllowAllAzureIPs"
  server_id        = azurerm_mssql_server.sql_server.id
  start_ip_address = "0.0.0.0"
  end_ip_address   = "0.0.0.0"
}