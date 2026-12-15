from api import lunex_mail


def test_reset_transport_requires_https_and_builds_private_links(monkeypatch):
    variables = {
        "LUNEX_ORIGIN": "http://local.example.test",
        "LUNEX_SMTP_HOST": "smtp.example.test",
        "LUNEX_SMTP_PORT": "465",
        "LUNEX_MAIL_FROM": "no-reply@example.test",
        "LUNEX_SMTP_USERNAME": "fake-user",
        "LUNEX_SMTP_PASSWORD": "fake-password",
    }
    for name, value in variables.items():
        monkeypatch.setenv(name, value)
    assert lunex_mail.reset_mailer() is None
    monkeypatch.setenv("LUNEX_ORIGIN", "https://lunex.example.test")
    mailer = lunex_mail.reset_mailer()
    assert mailer is not None
    output = []

    class FakeSMTP:
        def __init__(self, host, port, *, timeout, context):
            assert (host, port, timeout) == ("smtp.example.test", 465, 10)
            assert context.check_hostname

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return None

        def login(self, username, password):
            assert (username, password) == ("fake-user", "fake-password")

        def send_message(self, message):
            output.append(message)

    monkeypatch.setattr(lunex_mail.smtplib, "SMTP_SSL", FakeSMTP)
    mailer.send("guest@example.test", "abc123")
    mailer.send("guest@example.test")
    assert output[0]["To"] == "guest@example.test"
    assert "https://lunex.example.test/reset-password#abc123" in output[0].get_content()
    assert "abc123" not in output[1].get_content()
