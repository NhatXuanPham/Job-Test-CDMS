BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 3f553d40d23a

CREATE TABLE products (
    "productId" INTEGER NOT NULL, 
    sku VARCHAR(100), 
    "partnerSKU" VARCHAR(100), 
    "productName" VARCHAR(255), 
    "assetType" VARCHAR(50), 
    "hasSerial" BOOLEAN NOT NULL, 
    "hasExpiration" BOOLEAN NOT NULL, 
    color VARCHAR(50), 
    size VARCHAR(50), 
    description TEXT, 
    "isActive" BOOLEAN NOT NULL, 
    units JSONB, 
    categories JSONB, 
    "currentHash" VARCHAR(64) NOT NULL, 
    "createdAt" TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    "updatedAt" TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY ("productId")
);

CREATE INDEX ix_products_sku ON products (sku);

CREATE TABLE "productChanges" (
    id SERIAL NOT NULL, 
    "productId" INTEGER NOT NULL, 
    "contentHash" VARCHAR(64) NOT NULL, 
    source VARCHAR(20) NOT NULL, 
    changes JSONB NOT NULL, 
    "timeStamp" TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY("productId") REFERENCES products ("productId") ON DELETE CASCADE, 
    UNIQUE ("productId", "contentHash")
);

CREATE INDEX "ix_productChanges_productId" ON "productChanges" ("productId");

INSERT INTO alembic_version (version_num) VALUES ('3f553d40d23a') RETURNING alembic_version.version_num;

-- Running upgrade 3f553d40d23a -> 4e9c165e3825

ALTER TABLE "productChanges" DROP CONSTRAINT "productChanges_productId_fkey";

ALTER TABLE "productChanges" ADD CONSTRAINT "productChanges_productId_fkey" FOREIGN KEY("productId") REFERENCES products ("productId") DEFERRABLE INITIALLY DEFERRED;

UPDATE alembic_version SET version_num='4e9c165e3825' WHERE alembic_version.version_num = '3f553d40d23a';

COMMIT;

