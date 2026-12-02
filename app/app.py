# app/app.py
# FastAPI：框架本体  Depends：依赖注入  status：状态码工具包
from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session # 告诉编辑器：db 变量，是一个数据库 Session 对象

# 把咱们刚才准备好的底牌全拿过来
from app.database import engine, SessionLocal, Base
from app import models, schemas

# 魔法指令：去数据库里检查一下，如果没有 tasks 表，就按照 models.py 的图纸建一张
Base.metadata.create_all(bind=engine)

# 实例化 FastAPI
app = FastAPI(title="Task Manager API", version="2.0")

# 依赖注入：每当有一个请求进来，创建一个“数据库秘书”，请求结束自动下班
def get_db():
    db = SessionLocal() # 这里后面为什么会有(),什么时候要有()，我记得SessionLocal是一个窗口，这里是实例化吗，这里为什么还要实例化？不是已经有SessionLocal=sessionmaker了吗
    try:
        yield db # 类似return,不同的是程序不会直接终止，处理完后会执行finally
    finally:
        db.close()


# 核心接口：接收 POST 请求
# 200 代表成功（OK）。
# 404 代表找不到页面。
# 201 代表“新建资源成功”（Created）
@app.post("/tasks", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task_in: schemas.TaskCreate, db: Session = Depends(get_db)):
    # 1. 把安检员（Schema）检查过的数据，做成一个模型对象（Model）
    new_task = models.TaskModel(
        title=task_in.title,
        description=task_in.description
    )

    # 2. 让秘书把它存进数据库
    db.add(new_task)
    db.commit()
    db.refresh(new_task)  # 刷新一下，拿到数据库自动生成的 id 和时间

    # 3. 返回数据给前端
    return new_task