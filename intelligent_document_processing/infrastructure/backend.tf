#create an azure storage account with a container to storage the terraform statefile
terraform {
  backend "azurerm" {
    resource_group_name  = "tfstate-rg"
    storage_account_name = "tfstateidppipeline" # a unique name
    container_name       = "tfstate"
    key                  = "intelligent-document-processing-pipeline.terraform.tfstate"
  }
}