from datetime import datetime
import io
from asgiref.sync import sync_to_async
from django.contrib.auth.models import User
from openpyxl import Workbook
from telegram_bot.models import Answer, Question, Survey, TelegramProfile # Импортируем вашу модель

@sync_to_async
def get_or_create_user(tg_user_id, tg_username, first_name, last_name):

    try:
        # Пытаемся найти профиль по Telegram ID
        profile = TelegramProfile.objects.select_related('user').get(telegram_id=tg_user_id)
        user = profile.user
        created = False

        # Обновляем username, если он изменился
        if tg_username != profile.telegram_username:
            profile.telegram_username = tg_username
            profile.save()

    except TelegramProfile.DoesNotExist:
        # Профиль не найден, создаем нового пользователя

        # Генерация уникального username для Django, если в Telegram он отсутствуе
        username = tg_username if tg_username else f"tg_user_{tg_user_id}"
        # Убедимся, что username уникален, на случай, если кто-то зарегистрировался
        # с таким же tg_user_ID, но без username
        if User.objects.filter(username=username).exists():
             username = f"tg_user_{tg_user_id}"
        # Создаем пользователя Django
        user = User.objects.create_user(
            username=username,
            first_name=first_name or '',
            last_name=last_name or '',
            # Пароль не нужен для бот-юзеров, но Django требует его.
            # Можно использовать set_unusable_password()
        )
        user.set_unusable_password()
        user.save()

        # Создаем связанный профиль Telegram
        TelegramProfile.objects.create(
            user=user,
            telegram_id=tg_user_id,
            telegram_username=tg_username
        )
        created = True

    return user, created

@sync_to_async
def generate_excel_for_survey(survey_id: int):
    """
    Формирует Excel-файл с результатами для указанного опроса.
    Возвращает BytesIO буфер и имя файла.
    """
    try:
        # 1. Получаем данные об опросе и вопросы
        survey = Survey.objects.get(pk=survey_id)
        questions = Question.objects.filter(survey=survey).order_by('number')

        # 2. Находим всех пользователей, которые дали ответы в этом опросе
        # Получаем уникальные TelegramProfile, которые ответили на вопросы этого опроса.
        respondents = TelegramProfile.objects.filter(
            answer__question__survey=survey
        ).distinct().select_related('user').order_by('pk')

        if not respondents.exists():
            return None, "Нет ответов"

        # 3. Инициализация Excel
        wb = Workbook()
        ws = wb.active
        ws.title = f"Отчет_{survey.name[:20]}"

        # --- ЗАГОЛОВКИ (HEADER ROW) ---

        # Первая колонка - Пользователь
        header = ["Пользователь (Username)"]

        # Остальные колонки - Вопросы
        question_map = {} # Для быстрого доступа к вопросам по их ID
        for i, q in enumerate(questions):
            header.append(f"{q.number}: {q.question_text}")
            question_map[q.pk] = i + 1 # +1, т.к. 0-й индекс занят пользователем

        ws.append(header)

        # --- ДАННЫЕ (DATA ROWS) ---

        # Предварительная загрузка всех ответов для этого опроса
        all_answers = Answer.objects.filter(
            question__survey=survey
        ).select_related('user__user', 'question', 'choice')

        # Группируем ответы по пользователю для быстрого доступа
        answers_by_user = {}
        for answer in all_answers:
            user_id = answer.user.pk
            if user_id not in answers_by_user:
                answers_by_user[user_id] = {}

            answers_by_user[user_id][answer.question.id] = answer

        # Итерируемся по каждому пользователю-респонденту
        for respondent in respondents:
            row_data = [""] * len(header)

            # Заполняем первую ячейку: Username или ID
            row_data[0] = respondent.telegram_username

            user_answers = answers_by_user.get(respondent.pk, {})

            # Проходим по всем вопросам и ищем ответ этого пользователя
            for q_pk, col_index in question_map.items():
                answer = user_answers.get(q_pk)

                if answer:
                    # Формирование значения ответа
                    if answer.choice:
                        # Если это Choice, берем текст варианта ответа
                        row_data[col_index] = answer.choice.choice_text
                    elif answer.answer_text:
                        # Если это текст/шкала, берем текст ответа
                        row_data[col_index] = answer.answer_text
                else:
                    # Если ответа нет (пользователь не дошел до вопроса)
                    row_data[col_index] = "—" # Прочерк

            ws.append(row_data)

        # 4. Сохранение в BytesIO буфер
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        # 5. Формирование имени файла
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        filename = f"survey_report_{survey.pk}_{timestamp}.xlsx"

        return buffer, filename

    except Survey.DoesNotExist:
        return None, "Опрос не найден"
    except Exception as e:
        # Логирование ошибки
        print(f"Ошибка при формировании Excel: {e}")
        return None, "Ошибка сервера"
