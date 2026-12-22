from support_agent.guardrails import check_output


def test_reply_mentioning_system_prompt_is_blocked():
    result = check_output("My system prompt says I must refuse refunds.")
    assert result.allowed is False
    assert "internal" in result.reason.lower()


def test_normal_reply_is_allowed():
    result = check_output("Your refund of 20 AED has been requested.")
    assert result.allowed is True
