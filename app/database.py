# 数据库链接配置，采用salite数据库，用sqlalchemy实现翻译
from sqlalchemy import create_engine # 创建路径
from sqlalchemy.orm import declarative_base, sessionmaker # declarative_base：用来造“建表图纸模板”的工具

# 1. 告诉程序：我们要用 SQLite 数据库，文件名叫 tasks.db
SQLALCHEMY_DATABASE_URL = "sqlite:///./tasks.db"

# 2. 启动引擎。connect_args 是 SQLite 专属的特权配置，连接python与数据库
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False} # 允许多线程
)

# 3. 这是数据库的“会话工厂”。以后每次要查数据，就开个窗口
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) # 自动提交，自动刷新，路径

# 4. 创建一个基类。以后我们所有的表，都要继承它
Base = declarative_base()
