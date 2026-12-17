
from main import main


def test_add_user_command(tmp_path, capsys):
    result = main([
        "--data-dir", str(tmp_path),
        "add-user",
        "--name", "Alex",
        "--email", "alex@example.com"
    ])

    output = capsys.readouterr().out

    assert result == 0
    assert "Created user" in output


def test_list_users_command(tmp_path, capsys):
    main([
        "--data-dir", str(tmp_path),
        "add-user",
        "--name", "Alex",
        "--email", "alex@example.com"
    ])

    main([
        "--data-dir", str(tmp_path),
        "list-users"
    ])

    output = capsys.readouterr().out

    assert "Alex" in output
