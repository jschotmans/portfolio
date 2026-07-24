# This file focuses purely on Infrastructure


locals {
  # 1. Path to the folder containing the code (the "context")
  # From infrastructure/ to portfolio/ is two levels up: ../../
  docker_context_path = abspath("${path.module}/../../")

  # 2. Path to the kaggle.Dockerfile
  dockerfile_path = "${local.docker_context_path}/kaggle.Dockerfile"
}

# 1. Create the Registry first
resource "azurerm_container_registry" "acr" {
  name                = "kaggleacrprojectpipeline"
  resource_group_name = azurerm_resource_group.my_rg.name
  location            = azurerm_resource_group.my_rg.location
  sku                 = "Standard"
  admin_enabled       = true
  tags                = local.common_tags
}


# 2. Standard Logs and Environment
resource "azurerm_log_analytics_workspace" "logs" {
  name                = "kaggle-logs"
  location            = azurerm_resource_group.my_rg.location
  resource_group_name = azurerm_resource_group.my_rg.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = local.common_tags
}

resource "azurerm_container_app_environment" "env" {
  name                       = "kaggle-env"
  location                   = azurerm_resource_group.my_rg.location
  resource_group_name        = azurerm_resource_group.my_rg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id
  tags                       = local.common_tags
}

# 3. Create the App ONLY after the image has been pushed
resource "azurerm_container_app" "app" {
  name                         = "kaggle-webapp"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = azurerm_resource_group.my_rg.name
  revision_mode                = "Single"
  tags                         = local.common_tags

  # This is the secret for ACR authentication
  secret {
    name  = "registry-password"
    value = azurerm_container_registry.acr.admin_password
  }

  secret {
    name  = "db-password"
    value = azurerm_key_vault_secret.sql_pass_secret.value
  }

  registry {
    server               = azurerm_container_registry.acr.login_server
    username             = azurerm_container_registry.acr.admin_username
    password_secret_name = "registry-password"
  }

  template {
    min_replicas = 0
    max_replicas = 2

    container {
      name   = "kaggle-container"
      image  = "${azurerm_container_registry.acr.login_server}/kaggle-webapp:${var.container_image_tag}"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "ENVIRONMENT"
        value = var.app_environment
      }
      env {
        name  = "DB_SERVER"
        value = azurerm_mssql_server.sql_server.fully_qualified_domain_name
      }
      env {
        name  = "DB_NAME"
        value = azurerm_mssql_database.sql_db.name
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

  # Only depends on the environment now
  depends_on = [
    azurerm_container_app_environment.env
  ]

}

