# Esquema do Banco de Dados (Prisma)

```prisma
datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

generator client {
  provider = "prisma-client-js"
}

model RegistrationAttempt {
  id          String   @id @default(uuid())
  phoneNumber String
  targetUrl   String
  status      Status
  errorReason String?
  gifUrl      String?
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt

  @@map("registration_attempts")
}

enum Status {
  PENDING
  SUCCESS
  FAILURE
}
```
