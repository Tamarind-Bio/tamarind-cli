from tamarind import config


def test_precedence_flag_over_env_over_profile(tmp_path, monkeypatch):
    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("TAMARIND_API_KEY", raising=False)
    monkeypatch.delenv("TAMARIND_PROFILE", raising=False)

    # Profile on disk
    config.save_profile("default", api_key="from-profile")
    assert config.load_config().api_key == "from-profile"

    # Env beats profile
    monkeypatch.setenv("TAMARIND_API_KEY", "from-env")
    assert config.load_config().api_key == "from-env"

    # Explicit flag beats env
    assert config.load_config(api_key="from-flag").api_key == "from-flag"


def test_defaults_and_trailing_slash(tmp_path, monkeypatch):
    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("TAMARIND_API_BASE", raising=False)
    cfg = config.load_config(api_base="https://x.test/api")
    assert cfg.api_base == "https://x.test/api/"
    assert cfg.catalog_base == "https://mcp.tamarind.bio/"


def test_mask_key():
    assert config.mask_key(None) == "<none>"
    assert config.mask_key("sk_abcdefgh") == "sk_a…efgh"
    assert "*" in config.mask_key("short")


def test_v1_host_as_api_base_uses_its_classic_base(tmp_path, monkeypatch):
    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("TAMARIND_API_BASE", raising=False)
    assert config.load_config(api_base="https://api-staging.tamarind.bio").api_base == "https://staging.tamarind.bio/api/"
    assert config.load_config(api_base="https://api.tamarind.bio/").api_base == "https://app.tamarind.bio/api/"
    monkeypatch.setenv("TAMARIND_API_BASE", "https://api-staging.tamarind.bio")
    assert config.load_config().api_base == "https://staging.tamarind.bio/api/"


def test_other_bases_are_kept(tmp_path, monkeypatch):
    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("TAMARIND_API_BASE", raising=False)
    assert config.load_config(api_base="https://staging.tamarind.bio/api").api_base == "https://staging.tamarind.bio/api/"
    # A path on the v1 host is not a bare v1 base: left as given.
    assert config.load_config(api_base="https://api-staging.tamarind.bio/x").api_base == "https://api-staging.tamarind.bio/x/"
