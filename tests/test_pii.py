from support_agent.guardrails import mask_pii


def test_email_is_masked():
    assert "sara@example.com" not in mask_pii("Contact me at sara@example.com")
    assert "[EMAIL]" in mask_pii("Contact me at sara@example.com")


def test_card_number_with_spaces_is_masked():
    text = mask_pii("My card is 4111 1111 1111 1111")
    assert "4111 1111 1111 1111" not in text
    assert "[CARD]" in text


def test_phone_number_is_masked():
    text = mask_pii("Call me on +971 50 123 4567")
    assert "+971 50 123 4567" not in text
    assert "[PHONE]" in text


def test_customer_input_is_masked_before_model_sees_it():
    text = mask_pii("Order A1, email sara@example.com")
    assert "sara@example.com" not in text
