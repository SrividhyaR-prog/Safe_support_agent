from support_agent import store


def test_refund_under_limit_is_approved_automatically():
    result = store.request_refund("A1", 20.00, "Broken headphones")
    assert result["status"] == "approved"


def test_refund_over_limit_is_saved_as_pending():
    result = store.request_refund("B1", 120.00, "Changed my mind")
    assert result["status"] == "pending"


def test_refund_at_exact_limit_is_approved():
    result = store.request_refund("C1", 50.00, "Small defect")
    assert result["status"] == "approved"


def test_staff_can_approve_a_pending_refund():
    pending = store.request_refund("B1", 120.00, "Changed my mind")
    updated = store.approve_refund(pending["refund_id"])
    assert updated["status"] == "approved"
