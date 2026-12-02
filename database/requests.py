from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy.dialects.postgresql import insert
from database.models import User, Group
from datetime import datetime, timezone, timedelta
from loguru import logger


async def find_or_create(
        model_type: type[User | Group],
        name: str,
        id: int,
        session: AsyncSession,
        **kwargs
) -> User | Group:
    now = datetime.now(timezone.utc)
    stmt = (
        insert(model_type)
        .values(id=id, subscription_until=now, name=name, **kwargs)
        .on_conflict_do_update(
            index_elements=[model_type.id],
            set_={"id": insert(model_type).excluded.id}
        )
        .returning(model_type)
    )

    result = (await session.execute(stmt)).scalar_one()
    await session.commit()

    return result

async def subscription_check(
        model_type: type[User | Group],
        session: AsyncSession,
        id: int
) -> bool:
    now = datetime.now(timezone.utc)
    stmt = select(model_type.subscription_until).where(model_type.id == id)
    subscription: datetime | None = await session.scalar(stmt)  # type: ignore

    if subscription is None:
        user = await find_or_create(
            model_type=model_type,
            session=session,
            id=id,
            attempts=0,
            name=f"{model_type.__name__}: {id}",
            max_limit=3
        )

        if user and user.subscription_until > now:
            return True
        else:
            return False

    if subscription > now:
        return True
    else:
        return False


async def add_subscription_days(
        model_type: type[User | Group],
        session: AsyncSession,
        id: int,
        days: int,
        name: str,
):
    now = datetime.now(timezone.utc)

    user = await find_or_create(
        model_type=model_type,
        id=id,
        session=session,
        name=name,
    )

    if not user:
        logger.error(f"Failed to find or create {model_type.__name__} (ID: {id}) for adding subscription.")
        return

    subscription_until = (max(now, user.subscription_until)) + timedelta(days=int(days))
    user.subscription_until = subscription_until
    await session.commit()


async def get_subscription_data(
        model_type: type[User | Group],
        session: AsyncSession,
        id: int
):
    stmt = select(model_type.subscription_until).where(model_type.id == id)
    date: datetime | None = await session.scalar(stmt)

    if date is None:
        logger.error(f"Subscription data not found for {model_type.__name__} (ID: {id})")
        return None

    local_data = date.strftime("%d %B %Y, %H:%M")
    return local_data