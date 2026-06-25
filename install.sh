#!/bin/bash

echo "Создание группы security"
sudo groupadd security

echo "Создание пользователя user_s с ограниченными правами и добавление в группу security"
sudo useradd -m -s /bin/bash -g security user_s

echo "Установка пароля для пользователя (можно пропустить или задать через диалог)"
sudo passwd user_s

echo "Создание директории /home/security"
sudo mkdir -p /home/security

echo "Настройка прав доступа: только члены группы могут читать и изменять файлы"
sudo chown :security /home/security
sudo chmod 770 /home/security

echo "Распаковка архива pas_generate.tar.gz в директорию /home/security"
if [ -f pas_generate.tar.gz ]; then
    sudo tar -xzf pas_generate.tar.gz -C /home/security/
else
    echo "Архив pas_generate.tar.gz не найден!"
    exit 1
fi

echo "Создание файла passwords.txt и настройка прав доступа (только владелец)"
sudo touch /home/security/passwords.txt
sudo chown user_s:security /home/security/passwords.txt
sudo chmod 600 /home/security/passwords.txt

echo "Создание файла passwords.db и настройка прав доступа (только владелец)"
sudo touch /home/security/passwords.db
sudo chown user_s:security /home/security/passwords.db
sudo chmod 600 /home/security/passwords.db

echo "Установка завершена успешно!"

