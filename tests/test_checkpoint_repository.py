from datetime import date

from tenderradar.db.checkpoint_repository import get_checkpoint, save_checkpoint


def test_checkpoint_is_empty_then_saved_then_replaced(session) -> None:

    assert get_checkpoint(session, "test") is None
    save_checkpoint(session, "test", date(2026, 11, 27))
    assert get_checkpoint(session, "test") == date(2026, 11, 27)
    save_checkpoint(session, "test", date(2026, 11, 28))
    assert get_checkpoint(session, "test") == date(2026, 11, 28)
