import uuid

import pytest

from app.services.conversation import ConversationManager
from app.core.database import initialize_database


@pytest.fixture
def manager():
    initialize_database()
    return ConversationManager()


@pytest.fixture
def session_id(manager):
    sid = f"test_{uuid.uuid4()}"
    yield sid
    manager.clear(sid)  # runs even if the test fails


def test_conversation_persistence(manager, session_id):
    # ARRANGE
    manager.create_conversation(session_id)

    # ACT
    manager.save_message(
        session_id,
        {"role": "user", "content": "My name is Toby."},
    )
    messages = manager.get_or_create(session_id)

    # ASSERT (index 0 is the system message)
    assert messages[1]["role"] == "user"
    assert messages[1]["content"] == "My name is Toby."