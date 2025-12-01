import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from gateway.models import KeySettings, Provider


async def test_only_one_default_key_settings_allowed(test_session: AsyncSession) -> None:
    settings1 = KeySettings(is_default=True, allowed_providers={Provider.OPENAI})
    test_session.add(settings1)
    await test_session.flush()

    settings2 = KeySettings(is_default=True, allowed_providers={Provider.OPENAI})
    test_session.add(settings2)
    with pytest.raises(IntegrityError):
        await test_session.flush()
