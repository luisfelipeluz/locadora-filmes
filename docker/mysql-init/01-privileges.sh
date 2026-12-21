#!/bin/bash
# Roda só na primeira criação do volume do MySQL.
# Deixa o usuário da aplicação criar o banco de testes.
mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "GRANT ALL PRIVILEGES ON \`test\_%\`.* TO '$MYSQL_USER'@'%';"
