# 1. Configuration & Provider
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0" 
    }
  }
}

provider "azurerm" {
  features {}
}

# 2. Variables & Locals
variable "app_environment" {
  type    = string
  default = "development"
}

locals {
  common_tags = {
    Environment = var.app_environment
    Project     = "kaggle-project-pipeline"
    ManagedBy   = "Terraform"
    Owner       = "Jeroen Schotmans" 
  }
}

# 3. Reference to EXISTING Infrastructure
data "azurerm_client_config" "current" {}

data "azurerm_resource_group" "existing" {
  name = "kaggle-project-pipeline" 
}

data "azurerm_key_vault" "existing_vault" {
  name                = "kaggle-elec-prices-${data.azurerm_client_config.current.subscription_id}"
  resource_group_name = data.azurerm_resource_group.existing.name
}

data "azurerm_key_vault_secret" "sql_password" {
  name         = "sql-admin-password"
  key_vault_id = data.azurerm_key_vault.existing_vault.id
}

# 4. Azure Container Registry (ACR)
resource "azurerm_container_registry" "acr" {
  name                = "kaggleacrprojectpipeline" 
  resource_group_name = data.azurerm_resource_group.existing.name
  location            = "westus2"
  sku                 = "Standard"
  admin_enabled       = true
  tags                = local.common_tags
}

# 5. Log Analytics (Required for Container Apps)
resource "azurerm_log_analytics_workspace" "logs" {
  name                = "kaggle-logs"
  location            = "westus2"
  resource_group_name = data.azurerm_resource_group.existing.name
  sku                 = "PerGB2018" #pay-as-you-go pricing model (introduced in 2018)
  retention_in_days   = 30
  tags                = local.common_tags
}

# 6. Container App Environment (The "Network" for the app)
resource "azurerm_container_app_environment" "env" {
  name                       = "kaggle-env"
  location                   = "westus2"
  resource_group_name        = data.azurerm_resource_group.existing.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id
  tags                       = local.common_tags
}

# 7. The Container App
resource "azurerm_container_app" "app" {
  name                         = "kaggle-webapp"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = data.azurerm_resource_group.existing.name
  revision_mode                = "Single"
  tags                         = local.common_tags

  # Pull the password from Key Vault into the App's secure store
  secret {
    name  = "db-password"
    value = data.azurerm_key_vault_secret.sql_password.value
  }

  # Registry credentials so the app can pull the image
  secret {
    name  = "registry-password"
    value = azurerm_container_registry.acr.admin_password
  }

  template {
    container {
      name   = "kaggle-container"
      image  = "${azurerm_container_registry.acr.login_server}/kaggle-webapp:latest"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "ENVIRONMENT"
        value = var.app_environment
      }

      # DATABASE CONNECTION INFO
      env {
        name  = "DB_SERVER"
        value = "sql-server-electricity-prices-jsc.database.windows.net"
      }
      env {
        name  = "DB_NAME"
        value = "db-electricity-prices"
      }
      env {
        name  = "DB_USER"
        value = "sqladmin"
      }
      env {
        name        = "DB_PASSWORD"
        secret_name = "db-password" 
      }
    }
  }

  ingress {
    allow_insecure_connections = false
    external_enabled           = true
    target_port                = 80
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  registry {
    server               = azurerm_container_registry.acr.login_server
    username             = azurerm_container_registry.acr.admin_username
    password_secret_name = "registry-password"
  }
}

# 8. Output the URL
output "app_url" {
  value = azurerm_container_app.app.ingress[0].fqdn
}