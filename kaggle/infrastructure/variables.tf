#Add a variable for the image tag so GitHub can "tell" Terraform which version to deploy (create_az_container_app.tf)

variable "container_image_tag" {
  type        = string
  description = "The docker image tag provided by GitHub Actions"
}

# variable for personal access policy in create.az_sql_db.tf
variable "admin_object_id" {
  type        = string
  description = "The Object ID of the human administrator for Key Vault access"
}