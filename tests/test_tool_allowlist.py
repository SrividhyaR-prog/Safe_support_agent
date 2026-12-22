from support_agent import tools


def test_model_sees_exactly_three_customer_tools():
    visible = tools.visible_tools()
    assert sorted(visible) == sorted(
        ["lookup_order", "check_policy", "request_refund"]
    )


def test_staff_tools_are_hidden_from_model():
    visible = tools.visible_tools()
    assert "approve_refund" not in visible
    assert "reject_refund" not in visible
