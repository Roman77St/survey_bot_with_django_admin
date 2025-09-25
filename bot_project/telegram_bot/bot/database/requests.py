# import sqlite3
# import json


# from sqlalchemy import select
# from database.models import async_session, User, SurveyResults


# async def set_user(tg_id, full_name):
#     async with async_session() as session:
#         user = await session.scalar(select(User).where(User.tg_id == tg_id))
#         if not user:
#             session.add(User(tg_id=tg_id, tg_full_name=full_name))
#             await session.commit()


# async def set_result(tg_id, results):
#     async with async_session() as session:
#         user = await session.scalar(select(User).where(User.tg_id == tg_id))
#         session.add(SurveyResults(user_id=user.id, results=json.dumps(results)))
#         print(results)
#         await session.commit()


# def get_result(db_path="/home/roman/Рабочий стол/python/bot/survey_bot2/db.sqlite3"):
#     con = sqlite3.connect(db_path)
#     cur = con.cursor()
#     command = """SELECT users.tg_full_name, survey_results.results from survey_results
#                  JOIN users ON survey_results.user_id = users.id;"""
#     query = cur.execute(command).fetchall()
#     return query
