# providers.tf
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0" #latest version
    }
  }
}

provider "azurerm" {
  # We leave this empty because we aren't using Key Vault or 
  # other resources that require specific provider-level override behaviors.
  features {} 
}

# Shared Data & Variables
data "azurerm_client_config" "current" {}

variable "app_environment" {
  type    = string
  default = "development"
}

# Define the location variable with validation for the default regions
variable "location" {
  type        = string
  description = "Target Azure region from the approved default list"
  default     = "francecentral" # Primary preference

  validation {
    condition = contains(
      ["francecentral", "westeurope", "westus", "westus2"], 
      var.location
    )
    error_message = "Invalid region. Please choose one of following regions: francecentral, westeurope, westus, westus2."
  }
}

locals {
  common_tags = {
    Environment = var.app_environment
    Project     = "intelligent-document-processing-project-pipeline"
    ManagedBy   = "Terraform"
    Owner       = "Jeroen Schotmans" 
  }
}

# The Resource Group (Defined only once here)
resource "azurerm_resource_group" "my_rg" {
  name     = "intelligent-document-processing-project-pipeline"
  location = var.location  # Uses the validated region.
  tags     = local.common_tags  # Attached your common tags
}
