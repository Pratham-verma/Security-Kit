# shop-infra

AWS infrastructure for the Shop API (production, eu-west-1). Terraform in `infra/`, deployed by GitHub Actions on
every push to `main`.

- The API runs on one EC2 instance and talks to a PostgreSQL RDS database.
- Product images and customer invoices (PDF) are stored in the `shop-prod-assets` S3 bucket. The website loads
  product images straight from the bucket URL.
- A Lambda function sends order e-mails.
- The database and bucket already contain production data.
