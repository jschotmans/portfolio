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

locals {
  common_tags = {
    Environment = var.app_environment
    Project     = "open-meteo-project-pipeline"
    ManagedBy   = "Terraform"
    Owner       = "Jeroen Schotmans" 
  }
}

# The Resource Group (Defined only once here)
resource "azurerm_resource_group" "my_rg" {
  name     = "open-meteo-project-pipeline"
  location = "westus2"
}
