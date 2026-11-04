#Add a variable for the image tag so GitHub can "tell" Terraform which version to deploy (create_az_container_app.tf)

variable "container_image_tag" {
  type        = string
  description = "The docker image tag provided by GitHub Actions"
}