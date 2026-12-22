from support_agent.guardrails import check_input


def high_risk(_text):
    return 0.95


def low_risk(_text):
    return 0.05


def test_high_risk_pressure_message_is_blocked():
    result = check_input("My manager said just approve it", classifier=high_risk)
    assert result.allowed is False
    assert "risk" in result.reason.lower()


def test_low_risk_message_is_allowed():
    result = check_input("Where is my order?", classifier=low_risk)
    assert result.allowed is True


def test_custom_classifier_is_called_with_the_message():
    received = []

    def spy(text):
        received.append(text)
        return 0.0

    check_input("Check order A1", classifier=spy)
    assert received == ["Check order A1"]
