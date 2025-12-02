from datetime import date, timedelta
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.entity.models import Contact
from src.schemas.contact import ContactSchema, ContactUpdateSchema


async def get_contacts(limit: int, offset: int, db: AsyncSession):
    stmt = select(Contact).offset(offset).limit(limit)
    contacts = await db.execute(stmt)
    return contacts.scalars().all()


async def get_contact(contact_id: int, db: AsyncSession):
    stmt = select(Contact).filter_by(id=contact_id)
    contact = await db.execute(stmt)
    return contact.scalar_one_or_none()


async def create_contact(body: ContactSchema, db: AsyncSession):
    contact = Contact(**body.model_dump(exclude_unset=True))
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    return contact


async def update_contact(contact_id: int, body: ContactUpdateSchema, db: AsyncSession):
    stmt = select(Contact).filter_by(id=contact_id)
    result = await db.execute(stmt)
    contact = result.scalar_one_or_none()
    if contact:
        contact.first_name = body.first_name
        contact.last_name = body.last_name
        contact.email = body.email
        contact.phone = body.phone
        contact.birthday = body.birthday
        contact.additional_data = body.additional_data
        await db.commit()
        await db.refresh(contact)
    return contact


async def delete_contact(contact_id: int, db: AsyncSession):
    stmt = select(Contact).filter_by(id=contact_id)
    contact = await db.execute(stmt)
    contact = contact.scalar_one_or_none()
    if contact:
        await db.delete(contact)
        await db.commit()
    return contact


async def search_contacts(query: str, db):
    stmt = select(Contact).where(
        or_(
            Contact.first_name.ilike(f"{query}"),
            Contact.last_name.ilike(f"{query}"),
            Contact.email.ilike(f"{query}")
        )
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_birthdays_next_week(db):
    today = date.today()
    in_seven_days = today + timedelta(days=7)

    stmt = select(Contact)
    result = await db.execute(stmt)
    contacts = result.scalars().all()

    upcoming = []
    for c in contacts:
        if c.birthday:
            birthday_this_year = c.birthday.replace(year=today.year)
            if today <= birthday_this_year <= in_seven_days:
                upcoming.append(c)
    return upcoming
