import pytest

from validators import is_valid_email, password_strength


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        pytest.param("a@b.co", True, id="valid-email"),
        pytest.param("a@sub.test.com", True, id="subdomain-is-allowed"),
        pytest.param("ab.co", False, id="missing-at-sign"),
        pytest.param("a@@b.co", False, id="two-at-signs"),
        pytest.param("a.b@localhost", False, id="dot-only-in-local-part"),
        pytest.param("@b.co", False, id="empty-local-part"),
        pytest.param("a@test.com", False, id="blocked-domain"),
    ],
)
def test_is_valid_email(email, expected):
    assert is_valid_email(email) is expected


def test_email_with_leading_domain_dot_meets_literal_specification():
    # The docstring requires a dot in the domain and leaves label syntax open.
    assert is_valid_email("a@.com") is True


def test_blocked_domain_comparison_ignores_case():
    # Interpret the blocked domain as a DNS name, which is case-insensitive.
    assert is_valid_email("a@TeSt.CoM") is False


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        pytest.param("", "weak", id="empty"),
        pytest.param("abcdef1", "weak", id="seven-with-letter-and-digit"),
        pytest.param("abcdefg1", "strong", id="eight-with-letter-and-digit"),
        pytest.param("abcdefg!1", "strong", id="nine-with-letter-digit-and-symbol"),
        pytest.param("abcdefgh", "medium", id="eight-letters"),
        pytest.param("12345678", "medium", id="eight-digits"),
        pytest.param("!!!!!!!!", "medium", id="eight-symbols"),
    ],
)
def test_password_strength(password, expected):
    assert password_strength(password) == expected
