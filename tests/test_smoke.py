import pytest

from partyscribe import main


def test_main_says_hello(capsys: pytest.CaptureFixture[str]) -> None:
    main()
    assert "Hello" in capsys.readouterr().out
