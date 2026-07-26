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
  features {
    key_vault {
      # This ensures secrets are permanently deleted so you can recreate them instantly
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = false
    }
  }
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
    Project     = "kaggle-project-pipeline"
    ManagedBy   = "Terraform"
    Owner       = "Jeroen Schotmans" 
  }
}

# THE Resource Group (Defined only once here)
resource "azurerm_resource_group" "my_rg" {
  name     = "kaggle-project-pipeline"
  location = "westus2"
}
