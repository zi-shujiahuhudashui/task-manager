# app/app.py
# FastAPI：框架本体  Depends：依赖注入  status：状态码工具包
from fastapi import FastAPI, Depends, status, HTTPException
from sqlalchemy.orm import Session # 告诉编辑器：db 变量，是一个数据库 Session 对象
from collections import deque

# 把咱们刚才准备好的底牌全拿过来
from app.database import engine, SessionLocal, Base
from app import models, schemas

undo_stack=deque(maxlen=20)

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

    undo_stack.append({"action":"create","task_id":new_task.id})
    # 3. 返回数据给前端
    return new_task

@app.get("/tasks", response_model=list[schemas.TaskResponse])
def get_tasks(db: Session = Depends(get_db)):
    # db.query 查出所有数据
    tasks = db.query(models.TaskModel).all()
    return tasks

@app.put("/tasks/{task_id}", response_model=schemas.TaskResponse)
def update_task(task_id:str, task_in: schemas.TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(models.TaskModel).filter(models.TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    old_data = {
        "title":task.title,
        "description":task.description,
        "completed":task.completed,
        "completed_at":task.completed_at
    }
    if task_in.title is not None:
        task.title = task_in.title
    if task_in.description is not None:
        task.description = task_in.description
    if task_in.completed is not None:
        task.completed = task_in.completed
        # 顺手记录完成时间
        if task_in.completed:
            from datetime import datetime
            task.completed_at = datetime.now()
        else:
            task.completed_at = None
    db.commit()
    db.refresh(task)

    # 把修改操作压入栈，包含旧的快照
    undo_stack.append({"action": "update", "task_id": task.id, "old_data": old_data})

    return task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id:str, db: Session = Depends(get_db)):
    # .first() 取出列表里的第一个
    task = db.query(models.TaskModel).filter(models.TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    deleted_data = {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "completed": task.completed,
        "created_at": task.created_at,
        "completed_at": task.completed_at
    }
    db.delete(task)
    db.commit()
    undo_stack.append({"action": "delete", "data": deleted_data})
    return None


@app.post("/tasks/undo", status_code=status.HTTP_200_OK)
def undo_last_action(db: Session = Depends(get_db)):
    if not undo_stack:
        raise HTTPException(status_code=400, detail="没有可撤销的操作了")

    # 把栈顶（最后一步操作）弹出来
    last_action = undo_stack.pop()

    if last_action["action"] == "create":
        # 如果是新增，撤销就是删掉
        task = db.query(models.TaskModel).filter(models.TaskModel.id == last_action["task_id"]).first()
        if task:
            db.delete(task)
            db.commit()
        return {"message": "已撤销新增操作"}

    elif last_action["action"] == "update":
        # 如果是修改，撤销就是恢复旧数据
        task = db.query(models.TaskModel).filter(models.TaskModel.id == last_action["task_id"]).first()
        if task:
            old_data = last_action["old_data"]
            task.title = old_data["title"]
            task.description = old_data["description"]
            task.completed = old_data["completed"]
            task.completed_at = old_data["completed_at"]
            db.commit()
        return {"message": "已撤销修改操作"}

    elif last_action["action"] == "delete":
        # 如果是删除，撤销就是重新插回去
        data = last_action["data"]
        # 注意：这里要手动把原来的 id 和时间传进去，不能用数据库自动生成的
        restored_task = models.TaskModel(
            id=data["id"],
            title=data["title"],
            description=data["description"],
            completed=data["completed"],
            created_at=data["created_at"],
            completed_at=data["completed_at"]
        )
        db.add(restored_task)
        db.commit()
        return {"message": "已撤销删除操作"}
