# Define type of Environment
variable "app_environment" {
  type    = string
  default = "development"
}

# Common tags to be applied to all resources
locals {
  common_tags = {
    Environment = var.app_environment
    Project     = "kaggle-project-pipeline"
    ManagedBy   = "Terraform"
    Owner       = "Jeroen Schotmans" 
  }
}

terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

provider "azurerm" {
  features {}
}

# 1. Reference your existing Resource Group
data "azurerm_resource_group" "existing" {
  name = "kaggle-project-pipeline"
}

# 2. Azure Container Registry
resource "azurerm_container_registry" "acr" {
  name                = "kaggleacrprojectpipeline" 
  resource_group_name = data.azurerm_resource_group.existing.name
  location            = "westus2"
  sku                 = "Standard"
  admin_enabled       = true
  tags                = local.common_tags #tags
}

# 3. Log Analytics Workspace
resource "azurerm_log_analytics_workspace" "logs" {
  name                = "kaggle-logs"
  location            = "westus2"
  resource_group_name = data.azurerm_resource_group.existing.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = local.common_tags #tags
}

# 4. Container App Environment
resource "azurerm_container_app_environment" "env" {
  name                       = "kaggle-env"
  location                   = "westus2"
  resource_group_name        = data.azurerm_resource_group.existing.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id
  tags                       = local.common_tags #tags
}

# 5. The Container App
resource "azurerm_container_app" "app" {
  name                         = "kaggle-webapp"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = data.azurerm_resource_group.existing.name
  revision_mode                = "Single"
  
  # Apply tags here too
  tags = local.common_tags

  template {
    container {
      name   = "kaggle-container"
      image  = "${azurerm_container_registry.acr.login_server}/kaggle-webapp:latest"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "ENVIRONMENT"
        value = var.app_environment #Defined variable at the top of this IaC template
      }
    }
  }

  ingress {
    allow_insecure_connections = false
    external_enabled           = true
    target_port                = 80  #Match port in kaggle.Dockerfile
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

  secret {
    name  = "registry-password"
    value = azurerm_container_registry.acr.admin_password
  }
}

# Output the URL of the app
output "app_url" {
  value = azurerm_container_app.app.ingress[0].fqdn
}