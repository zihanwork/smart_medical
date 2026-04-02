import os
from pathlib import Path

import dotenv

# 项目根目录下的 .env（不依赖当前工作目录是否在项目根）
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
# override=True：避免 shell 里空的 DEEPSEEK_API_KEY= 挡住项目根 .env 里的真实密钥
dotenv.load_dotenv(ROOT_DIR / ".env", override=True)
dotenv.load_dotenv(override=True)

# 数据库配置
MYSQL_CONFIG = {
    "host":"127.0.0.1",
    "port":3306,
    "user":"root",
    "password":"123456",
    "database":"smart_medical"
}

NEO4J_CONFIG = {
    "uri":"bolt://127.0.0.1:7687",
    "auth":("neo4j","abc123456")
}

# 路径配置
WEB_STATIC_DIR = ROOT_DIR / "src" / "backend" / "templates"
VECTOR_STORE_DIR = ROOT_DIR / "data" / "vectorstore"

# 嵌入模型：优先环境变量 EMBEDDING_MODEL；否则若本地目录存在则用本地；否则从 Hugging Face 拉取
EMBEDDING_MODEL_LOCAL_DIR = ROOT_DIR / "pretrained" / "bge-base-zh-v1.5"
EMBEDDING_MODEL_HF_ID = "BAAI/bge-base-zh-v1.5"
# 兼容旧引用：仅表示「默认本地目录」路径
EMBEDDING_MODEL_PATH = EMBEDDING_MODEL_LOCAL_DIR


def embedding_model_name() -> str:
    """供 HuggingFaceEmbeddings / SentenceTransformer 的 model 名或本地路径。"""
    override = os.environ.get("EMBEDDING_MODEL", "").strip()
    if override:
        return override
    if EMBEDDING_MODEL_LOCAL_DIR.is_dir():
        return str(EMBEDDING_MODEL_LOCAL_DIR)
    return EMBEDDING_MODEL_HF_ID
# 其他配置
AGENT_WITH_MEMORY = True
AGENT_STREAM_OUTPUT = True


def embedding_torch_device() -> str:
    """供 HuggingFace 嵌入使用：CUDA > Apple MPS > CPU。"""
    import torch

    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def deepseek_api_key() -> str:
    """DeepSeek API Key；未设置时给出项目 .env 路径便于排查。"""
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if key:
        return key
    env_file = ROOT_DIR / ".env"
    raise RuntimeError(
        "未读取到 DEEPSEEK_API_KEY。请在项目根目录 .env 中添加一行（不要引号）：\n"
        f"  DEEPSEEK_API_KEY=你的密钥\n\n"
        f"期望的 .env 路径：{env_file}\n"
        f"该文件是否存在：{env_file.is_file()}\n"
        "若已在 shell 里 export 过空变量，请先 unset DEEPSEEK_API_KEY 再启动，或依赖上述 .env（已启用 override）。"
    )