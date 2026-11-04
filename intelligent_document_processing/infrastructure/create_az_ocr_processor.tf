# Generate a short random suffix so the OCR account name is globally unique
resource "random_string" "unique_suffix" {
  length  = 6
  special = false
  upper   = false
}

# 1. The Azure AI Document Intelligence (OCR) Resource
resource "azurerm_cognitive_account" "ocr" {
  name                = "ocr-idp-${var.app_environment}-${random_string.unique_suffix.result}"
  location            = azurerm_resource_group.my_rg.location
  resource_group_name = azurerm_resource_group.my_rg.name
  
  # "FormRecognizer" is the kind for Azure AI Document Intelligence
  kind                = "FormRecognizer"
  sku_name            = "S0" # Standard tier (supports multi-page PDFs and images)

  # Custom subdomain is required for Entra ID / token authentication (https://<subdomain>.cognitiveservices.azure.com/)
  custom_subdomain_name = "ocr-idp-${var.app_environment}-${random_string.unique_suffix.result}"

  # Disable local API keys if you want strict Entra ID enforcement (optional, but recommended)
  local_auth_enabled = false 

  tags = local.common_tags
}

# 2. Output the endpoint URL
output "ocr_endpoint" {
  description = "The endpoint URL for Document Intelligence"
  value       = azurerm_cognitive_account.ocr.endpoint
}