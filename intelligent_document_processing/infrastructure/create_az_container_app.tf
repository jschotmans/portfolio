# This file focuses purely on Infrastructure


locals {
  # Path to the folder containing the code (the "context")
  # From infrastructure/ to portfolio/ is two levels up: ../../
  docker_context_path = abspath("${path.module}/../../")

  # 2. Path to the open_meteo.Dockerfile
  dockerfile_path = "${local.docker_context_path}/intelligent_document_processing.Dockerfile"
}

# 1. Create the Registry first
resource "azurerm_container_registry" "acr" {
  name                = "intelligentdocumentprocessingacrprojectpipeline" #Needs to match GitHub secrets
  resource_group_name = azurerm_resource_group.my_rg.name
  location            = azurerm_resource_group.my_rg.location
  sku                 = "Standard"
  admin_enabled       = true
  tags                = local.common_tags
}


# 2. Standard Logs and Environment
resource "azurerm_log_analytics_workspace" "logs" {
  name                = "intelligentdocumentprocessing-logs"
  location            = azurerm_resource_group.my_rg.location
  resource_group_name = azurerm_resource_group.my_rg.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = local.common_tags
}

resource "azurerm_container_app_environment" "env" {
  name                       = "intelligentdocumentprocessing-env"
  location                   = azurerm_resource_group.my_rg.location
  resource_group_name        = azurerm_resource_group.my_rg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id
  tags                       = local.common_tags
}

# 3. Create Storage Account for persistent file storage
resource "azurerm_storage_account" "storage" {
  name                     = "intelligentdocumentprocessingstorage${replace(var.app_environment, "-", "")}"
  resource_group_name      = azurerm_resource_group.my_rg.name
  location                 = azurerm_resource_group.my_rg.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  tags                     = local.common_tags
}

# 4. Create File Share for Excel or CSV files
resource "azurerm_storage_share" "idp-output-share" {
  name                 = "idp-output-share"
  storage_account_id   = azurerm_storage_account.storage.id
  quota                = 10  # 10 GB quota
}

# 5. Get storage account access key for mounting
resource "azurerm_storage_account_network_rules" "storage_rules" {
  storage_account_id         = azurerm_storage_account.storage.id
  default_action             = "Allow"
  virtual_network_subnet_ids = []
}

# 5b. Register storage with the Container App environment
resource "azurerm_container_app_environment_storage" "file-storage" {
  name                         = "file-storage"
  container_app_environment_id = azurerm_container_app_environment.env.id
  account_name                 = azurerm_storage_account.storage.name
  share_name                   = azurerm_storage_share.idp-output-share.name
  access_key                   = azurerm_storage_account.storage.primary_access_key
  access_mode                  = "ReadWrite"
}

resource "azurerm_application_insights" "app_insights" {
  name                = "idp-app-insights"
  location            = azurerm_resource_group.my_rg.location
  resource_group_name = azurerm_resource_group.my_rg.name
  application_type    = "web"
  workspace_id        = azurerm_log_analytics_workspace.logs.id
  tags                = local.common_tags
}


# Create the App ONLY after the image has been pushed
resource "azurerm_container_app" "app" {
  name                         = "idp-webapp"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = azurerm_resource_group.my_rg.name
  revision_mode                = "Single"
  identity {
    type = "SystemAssigned"
  }
  tags                         = local.common_tags

  # This is the secret for ACR authentication
  secret {
    name  = "registry-password"
    value = azurerm_container_registry.acr.admin_password
  }

  # Storage account credentials for Azure File Share
  secret {
    name  = "storage-account-name"
    value = azurerm_storage_account.storage.name
  }

  secret {
    name  = "storage-account-key"
    value = azurerm_storage_account.storage.primary_access_key
  }

  # This tells the app to USE the secret for the registry
  registry {
    server               = azurerm_container_registry.acr.login_server
    username             = azurerm_container_registry.acr.admin_username
    password_secret_name = "registry-password" # Must match the name in the secret block above
  }

  template {
    min_replicas = 0
    max_replicas = 2

    # Mount the Azure File Share for persistent storage
    volume {
      name         = "idp-output-volume"
      storage_type = "AzureFile"
      storage_name = "file_storage"
    }

    container {
      name   = "intelligentdocumentprocessing-container"
      image  = "${azurerm_container_registry.acr.login_server}/intelligentdocumentprocessing-webapp:${var.container_image_tag}"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "ENVIRONMENT"
        value = var.app_environment
      }
        # Injects the OCR endpoint automatically into the Python app
      env {
        name  = "AZURE_DOC_INTEL_ENDPOINT"
        value = azurerm_cognitive_account.ocr.endpoint
      }

      # Azure AI Services / OpenAI Endpoint (For LangChain LLM)
      env {
        name  = "AZURE_OPENAI_ENDPOINT"
        value = azurerm_cognitive_account.ai_services.endpoint
      }

      # Deployed Model Name
      env {
        name  = "AZURE_OPENAI_DEPLOYMENT"
        value = azurerm_cognitive_deployment.gpt.name
      }

      # Application Insights
      env {
        name  = "APPLICATIONINSIGHTS_CONNECTION_STRING"
        value = azurerm_application_insights.app_insights.connection_string
      }

      # Mount the storage volume to the container
      volume_mounts {
        name = "idp-output-volume"
        path = "/app/processed_output"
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

  # Only depends on the environment and storage resources now
  depends_on = [
    azurerm_container_app_environment.env,
    azurerm_container_app_environment_storage.file-storage
  ]

}

# The role assignment to OCR access:
resource "azurerm_role_assignment" "container_app_ocr_access" {
  scope                = azurerm_cognitive_account.ocr.id
  role_definition_name = "Cognitive Services User"
  principal_id         = azurerm_container_app.app.identity[0].principal_id
}

# Grants the Container App's Managed Identity permission to call the Foundry / OpenAI model
resource "azurerm_role_assignment" "container_app_foundry_access" {
  scope                = azurerm_cognitive_account.ai_services.id
  role_definition_name = "Cognitive Services OpenAI User"
  principal_id         = azurerm_container_app.app.identity[0].principal_id
}


