from app.utils.prompt_safety import safe_user_content


def test_safe_user_content_delimits():
    s = safe_user_content("hello")
    assert s.startswith("<UNTRUSTED_USER_CONTENT>")
    assert s.endswith("</UNTRUSTED_USER_CONTENT>")
