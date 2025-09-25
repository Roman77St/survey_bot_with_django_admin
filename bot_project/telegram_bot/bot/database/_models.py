
class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id = mapped_column(BigInteger)
    tg_full_name: Mapped[str] = mapped_column(String(100), default='unknown')

class SurveyResults(Base):
    __tablename__ = 'survey_results'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    results = mapped_column(Text, default="Отсутствует")

async def async_conn_bd():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)