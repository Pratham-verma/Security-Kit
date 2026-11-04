resource "aws_security_group" "app" {
  name   = "shop-app"
  vpc_id = data.aws_vpc.main.id

  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "SSH for the team"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "app" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = "t3.small"
  vpc_security_group_ids = [aws_security_group.app.id]
  iam_instance_profile   = aws_iam_instance_profile.app.name

  user_data = <<-EOT
    #!/bin/bash
    echo "DATABASE_URL=postgres://shop_admin:Sup3rS3cret-db-2026@${aws_db_instance.main.address}:5432/shop" >> /etc/shop.env
    echo "JWT_SECRET=7d9f2a61c0b84e3fa5d1c8e2b6f0a943" >> /etc/shop.env
    systemctl restart shop-api
  EOT

  tags = { Name = "shop-api" }
}

resource "aws_lambda_function" "mailer" {
  function_name = "shop-order-mailer"
  role          = aws_iam_role.app.arn
  runtime       = "nodejs16.x"
  handler       = "index.handler"
  filename      = "../app/mailer.zip"

  environment {
    variables = {
      SMTP_PASSWORD = "mailpass-8c1e0f7a2b"
    }
  }
}

resource "aws_lambda_function_url" "mailer" {
  function_name      = aws_lambda_function.mailer.function_name
  authorization_type = "NONE"
}
