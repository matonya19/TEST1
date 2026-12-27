#!/usr/bin/env bash
# Обновление ботов на сервере: bash /opt/dna-bot/telegram-bot/update.sh
set -e
# Качаем только ветку ботов: в других ветках репозитория лежат большие видео.
git -c safe.directory='*' -C /opt/dna-bot config remote.origin.fetch "+refs/heads/instagram-bot:refs/remotes/origin/instagram-bot"
git -c safe.directory='*' -C /opt/dna-bot pull -q origin instagram-bot
chown -R dnabot:dnabot /opt/dna-bot   # иначе боты не смогут писать в свои базы
systemctl restart dna-bot dna-bot-instagram
sleep 5
echo "Telegram-бот: $(systemctl is-active dna-bot)  Instagram-автоответчик: $(systemctl is-active dna-bot-instagram)"
