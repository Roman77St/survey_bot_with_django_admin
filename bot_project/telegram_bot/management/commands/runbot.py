from django.core.management.base import BaseCommand

from telegram_bot.bot.app import runbot

class Command(BaseCommand):
    help = 'Запускает Telegram бота'

    def handle(self, *args, **options):
        runbot()
