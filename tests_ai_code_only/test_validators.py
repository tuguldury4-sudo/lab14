import pytest

from validators import is_valid_email, password_strength


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        pytest.param("alice@example.com", True, id="ordinary-email"),
        pytest.param("alice.example.com", False, id="missing-at-sign"),
        pytest.param("alice@test.com", False, id="blocked-domain"),
        pytest.param("@example.com", True, id="empty-local-part"),
        pytest.param("alice@@example.com", True, id="two-at-signs"),
        pytest.param("alice@example", True, id="domain-without-dot"),
        pytest.param("alice@TEST.COM", True, id="uppercase-blocked-domain"),
    ],
)
def test_is_valid_email(email, expected):
    assert is_valid_email(email) is expected


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        pytest.param("", "weak", id="empty"),
        pytest.param("abcdef1", "weak", id="seven-with-letter-and-digit"),
        pytest.param("abcdefg1", "strong", id="eight-with-letter-and-digit"),
        pytest.param("abcdefghi1", "strong", id="above-eight-with-letter-and-digit"),
        pytest.param("abcdefgh", "medium", id="letters-without-digit"),
        pytest.param("12345678", "medium", id="digits-without-letter"),
        pytest.param("!!!!!!!!", "medium", id="symbols-only"),
    ],
)
def test_password_strength(password, expected):
    assert password_strength(password) == expected
