# Create a lightweight AI services (Foundry-ready, zero Key Vault needed)

# 0. Add the missing random string generator
resource "random_string" "unique" {
  length  = 5
  special = false
  upper   = false
}

# 1. Lightweight Azure AI Services 
resource "azurerm_cognitive_account" "ai_services" {
  name                  = "idp-aiservices-${random_string.unique.result}"
  location              = azurerm_resource_group.my_rg.location
  resource_group_name   = azurerm_resource_group.my_rg.name
  kind                  = "AIServices" # Opens directly in ai.azure.com (Foundry)
  sku_name              = "S0"
  custom_subdomain_name = "idp-aiservices-${random_string.unique.result}"

  tags = local.common_tags
}

# 2. Deploy GPT-4o-mini Model
resource "azurerm_cognitive_deployment" "gpt" {
  name                 = "gpt-4o"
  cognitive_account_id = azurerm_cognitive_account.ai_services.id

  model {
    format  = "OpenAI"
    name    = "gpt-4o" # Official Azure model name
    # Omit 'version' so Azure resolves the newest active version automatically
  }

  sku {
    name    = "GlobalStandard" # Tier must be GlobalStandard or Standard
    capacity = 20         # 20,000 Tokens epr minute to safely batch-process
  }
}

# 3. Grant Container App Keyless Access (RBAC)
resource "azurerm_role_assignment" "app_openai_access" {
  scope                = azurerm_cognitive_account.ai_services.id
  role_definition_name = "Cognitive Services OpenAI User"
  principal_id         = azurerm_container_app.app.identity[0].principal_id
}