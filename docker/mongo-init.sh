#!/bin/bash
set -e

echo "🚀 Initialisation MongoDB : création des utilisateurs applicatifs..."

# ✅ On s'authentifie d'abord en tant qu'admin root
mongosh -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin <<EOF

use ${APP_DB}

// Création utilisateur readWrite
db.createUser({
  user: "${APP_RW_USER}",
  pwd:  "${APP_RW_PWD}",
  roles: [{ role: "readWrite", db: "${APP_DB}" }]
});

// Création utilisateur read-only
db.createUser({
  user: "${APP_RO_USER}",
  pwd:  "${APP_RO_PWD}",
  roles: [{ role: "read", db: "${APP_DB}" }]
});

print("✅ Utilisateurs applicatifs créés sur la base '${APP_DB}'");
print("   - ${APP_RW_USER} (readWrite)");
print("   - ${APP_RO_USER} (read)");

EOF

echo "✅ Initialisation MongoDB terminée avec succès !"