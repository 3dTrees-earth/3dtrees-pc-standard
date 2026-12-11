"""Galaxy's version command."""
from pc_standard import __version__
from pc_standard.cli import main


def test_version_flag(capsys):
    assert main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == __version__
