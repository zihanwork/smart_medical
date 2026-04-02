"""配置与关键路径存在性检查。"""
from pathlib import Path

from configuration import config


def test_root_dir_exists():
    assert config.ROOT_DIR.is_dir()


def test_web_static_dir_points_to_templates():
    assert config.WEB_STATIC_DIR.is_dir()
    assert (config.WEB_STATIC_DIR / "index.html").is_file()


def test_data_paths_under_project():
    assert config.VECTOR_STORE_DIR.parent.name == "data"
    assert config.VECTOR_STORE_DIR.parent.parent == config.ROOT_DIR


def test_embedding_local_dir_constant():
    p = Path(config.EMBEDDING_MODEL_PATH)
    assert "bge-base-zh" in str(p)
    assert p.parent.name == "pretrained"


def test_embedding_model_name_falls_back_to_hf_when_no_local_dir():
    name = config.embedding_model_name()
    assert name == config.EMBEDDING_MODEL_HF_ID or Path(name).is_dir()
