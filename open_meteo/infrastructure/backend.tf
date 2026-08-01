#create an azure storage account with a container to storage the terraform statefile
terraform {
  backend "azurerm" {
    resource_group_name  = "tfstate-rg"
    storage_account_name = "tfstatemeteopipeline" # a unique name
    container_name       = "tfstate"
    key                  = "meteo-pipeline.terraform.tfstate"
  }
}