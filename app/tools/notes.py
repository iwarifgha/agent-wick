from app.services.notes import fetch_all_notes, save_note


def get_notes() -> list[dict]:
     return fetch_all_notes()


def save_note(title: str, content: str):
    return save_note(title=title, content=content)
